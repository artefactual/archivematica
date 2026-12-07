import importlib
from unittest import mock
from uuid import UUID

import pytest
from django.apps import apps
from django.db.backends.base.schema import BaseDatabaseSchemaEditor
from django.test import Client
from django.urls import reverse

from archivematica.dashboard.fpr.models import FormatVersion
from archivematica.dashboard.fpr.models import IDCommand
from archivematica.dashboard.fpr.models import IDRule
from archivematica.dashboard.fpr.models import IDTool

migration = importlib.import_module(
    "archivematica.dashboard.fpr.migrations.0056_repair_fido_command_revisions"
)

FIDO_163_ORIGINAL_CMD_UUID: str = migration.FIDO_163_ORIGINAL_CMD_UUID
FIDO_163_REVISION_CMD_UUID = "25734211-bdad-45d4-9f01-fcbb77bdb58b"
FIDO_164_CMD_UUID: str = migration.FIDO_164_CMD_UUID

FIDO_163 = "Identify using Fido 1.6.3rc1"
FIDO_164 = "Identify using Fido 1.6.4rc1"
DROID = "Identify using DROID"
FILE_EXTENSION = "Identify by File Extension"
SIEGFRIED_1115 = "Identify using Siegfried 1.11.5"

# Stand-ins for the scripts of the commands, which the tests only compare. The
# revision of the 1.6.3 command has the package script and the other Fido
# commands have the /usr/lib script.
USR_LIB_SCRIPT = "script that loads the extensions file from /usr/lib"
PACKAGE_SCRIPT = "script that loads the extensions file from the package"
SITE_SCRIPT = "script edited on a site"
OTHER_SCRIPT = "script of another command"
SIEGFRIED_SCRIPT = "script that runs Siegfried"


def create_command(
    description: str,
    script: str,
    tool: IDTool | None,
    replaces: IDCommand | None = None,
    uuid: str | None = None,
    enabled: bool = False,
    config: str = "PUID",
    script_type: str = "pythonScript",
) -> IDCommand:
    """Create a command which, unless told otherwise, is a disabled Python
    command that outputs PUIDs, as the Fido commands are.
    """
    command = IDCommand(
        description=description,
        config=config,
        script=script,
        script_type=script_type,
        tool=tool,
        replaces=replaces,
        enabled=enabled,
    )
    if uuid is not None:
        command.uuid = UUID(uuid)
    # bulk_create() does not call IDCommand.save(), which disables the command
    # that is enabled when it saves another enabled one.
    IDCommand.objects.bulk_create([command])

    return IDCommand.objects.get(uuid=command.uuid)


def command(uuid: str) -> IDCommand:
    return IDCommand.objects.get(uuid=uuid)


def enabled_commands() -> list[tuple[str, str]]:
    """The description and the script of the enabled commands, in the order in
    which identification looks for the command to run.
    """
    return list(
        IDCommand.objects.filter(enabled=True)
        .order_by("description")
        .values_list("description", "script")
    )


def run_migration() -> None:
    migration.data_migration_up(
        apps, mock.create_autospec(BaseDatabaseSchemaEditor, instance=True)
    )


@pytest.fixture
def fido_commands(idtool: IDTool) -> None:
    """The Fido commands as the migration finds them, all of them disabled."""
    # The test database holds the real commands unless an earlier test flushed
    # it, so the fixture starts from none in both cases.
    IDCommand.objects.all().delete()
    original = create_command(
        FIDO_163,
        USR_LIB_SCRIPT,
        idtool,
        uuid=FIDO_163_ORIGINAL_CMD_UUID,
    )
    create_command(
        FIDO_163,
        PACKAGE_SCRIPT,
        idtool,
        replaces=original,
        uuid=FIDO_163_REVISION_CMD_UUID,
    )
    create_command(
        FIDO_164,
        USR_LIB_SCRIPT,
        idtool,
        replaces=original,
        uuid=FIDO_164_CMD_UUID,
    )


@pytest.fixture
def siegfried_command(fido_commands: None, idtool: IDTool) -> IDCommand:
    """The Siegfried command, which sites have enabled by default."""
    return create_command(SIEGFRIED_1115, SIEGFRIED_SCRIPT, idtool, enabled=True)


@pytest.mark.django_db
def test_migration_reattaches_the_164_command_to_the_current_163_revision(
    fido_commands: None,
) -> None:
    run_migration()

    fido_164 = command(FIDO_164_CMD_UUID)
    assert (fido_164.replaces_id, fido_164.script) == (
        UUID(FIDO_163_REVISION_CMD_UUID),
        PACKAGE_SCRIPT,
    )


@pytest.mark.django_db
def test_migration_makes_the_dashboard_list_only_the_164_command(
    dashboard_uuid: UUID, admin_client: Client, fido_commands: None
) -> None:
    run_migration()

    response = admin_client.get(reverse("fpr:idcommand_list"))

    assert [
        row["command"] for row in response.context["fpr_table_payload"]["rows"]
    ] == [FIDO_164]


@pytest.mark.django_db
def test_migration_moves_the_rules_of_the_current_163_revision_to_the_164_command(
    fido_commands: None, format_version: FormatVersion
) -> None:
    rules = [
        IDRule.objects.create(
            command=command(uuid), format=format_version, command_output="fmt/43"
        )
        for uuid in (FIDO_163_REVISION_CMD_UUID, FIDO_163_ORIGINAL_CMD_UUID)
    ]

    run_migration()

    assert [IDRule.objects.get(pk=rule.pk).command_id for rule in rules] == [
        UUID(FIDO_164_CMD_UUID),
        UUID(FIDO_163_ORIGINAL_CMD_UUID),
    ]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "enabled",
    [
        [FIDO_163_REVISION_CMD_UUID],
        [FIDO_163_ORIGINAL_CMD_UUID, FIDO_163_REVISION_CMD_UUID],
        [FIDO_163_REVISION_CMD_UUID, FIDO_164_CMD_UUID],
    ],
    ids=[
        "current revision",
        "original command and current revision",
        "current revision and 1.6.4 command",
    ],
)
def test_migration_enables_the_164_command_in_place_of_the_enabled_current_163_revision(
    siegfried_command: IDCommand, enabled: list[str]
) -> None:
    IDCommand.objects.filter(uuid__in=enabled).update(enabled=True)

    run_migration()

    assert enabled_commands() == [
        (FIDO_164, PACKAGE_SCRIPT),
        (SIEGFRIED_1115, SIEGFRIED_SCRIPT),
    ]


@pytest.mark.django_db
def test_migration_enables_no_command_on_a_site_that_identifies_with_another_tool(
    siegfried_command: IDCommand,
) -> None:
    run_migration()

    assert enabled_commands() == [(SIEGFRIED_1115, SIEGFRIED_SCRIPT)]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "edit",
    [
        {"description": "Local Fido 1.6.4rc1"},
        {"config": "MIME"},
        {"script": SITE_SCRIPT},
        {"script_type": "bashScript"},
    ],
    ids=["description", "config", "script", "script type"],
)
def test_migration_changes_nothing_when_the_164_command_was_edited(
    fido_commands: None, edit: dict[str, str]
) -> None:
    IDCommand.objects.filter(uuid=FIDO_163_REVISION_CMD_UUID).update(enabled=True)
    IDCommand.objects.filter(uuid=FIDO_164_CMD_UUID).update(**edit)
    edited = command(FIDO_164_CMD_UUID)

    run_migration()

    fido_164 = command(FIDO_164_CMD_UUID)
    assert (
        fido_164.replaces_id,
        fido_164.config,
        fido_164.script,
        fido_164.script_type,
    ) == (
        UUID(FIDO_163_ORIGINAL_CMD_UUID),
        edited.config,
        edited.script,
        edited.script_type,
    )
    assert enabled_commands() == [(FIDO_163, PACKAGE_SCRIPT)]


@pytest.mark.django_db
def test_migration_changes_nothing_when_the_164_command_was_given_another_tool(
    fido_commands: None,
) -> None:
    IDCommand.objects.filter(uuid=FIDO_163_REVISION_CMD_UUID).update(enabled=True)
    IDCommand.objects.filter(uuid=FIDO_164_CMD_UUID).update(
        tool=IDTool.objects.create()
    )

    run_migration()

    fido_164 = command(FIDO_164_CMD_UUID)
    assert (fido_164.replaces_id, fido_164.script) == (
        UUID(FIDO_163_ORIGINAL_CMD_UUID),
        USR_LIB_SCRIPT,
    )
    assert enabled_commands() == [(FIDO_163, PACKAGE_SCRIPT)]


@pytest.mark.django_db
def test_migration_repairs_a_164_command_saved_unchanged_in_the_dashboard(
    dashboard_uuid: UUID, admin_client: Client, fido_commands: None, idtool: IDTool
) -> None:
    IDCommand.objects.filter(uuid=FIDO_163_REVISION_CMD_UUID).update(enabled=True)
    # Like the real scripts, this one has several lines between two line
    # breaks. Saving it changes it: the form strips the line breaks around it
    # and a browser submits the others as CRLF.
    script = "\nfirst line\nsecond line\n"
    IDCommand.objects.filter(
        uuid__in=[FIDO_163_ORIGINAL_CMD_UUID, FIDO_164_CMD_UUID]
    ).update(script=script)
    admin_client.post(
        reverse("fpr:idcommand_edit", args=[FIDO_164_CMD_UUID]),
        {
            "tool": str(idtool.uuid),
            "description": FIDO_164,
            "config": "PUID",
            "script_type": "pythonScript",
            "script": script.replace("\n", "\r\n"),
        },
    )
    assert command(FIDO_164_CMD_UUID).script == "first line\r\nsecond line"

    run_migration()

    assert enabled_commands() == [(FIDO_164, PACKAGE_SCRIPT)]


@pytest.mark.django_db
def test_migration_changes_nothing_when_the_164_command_was_revised(
    fido_commands: None,
) -> None:
    IDCommand.objects.filter(uuid=FIDO_163_REVISION_CMD_UUID).update(enabled=True)
    revised = command(FIDO_164_CMD_UUID)
    create_command(FIDO_164, SITE_SCRIPT, revised.tool, replaces=revised)

    run_migration()

    fido_164 = command(FIDO_164_CMD_UUID)
    assert (fido_164.replaces_id, fido_164.script) == (
        UUID(FIDO_163_ORIGINAL_CMD_UUID),
        USR_LIB_SCRIPT,
    )
    assert enabled_commands() == [(FIDO_163, PACKAGE_SCRIPT)]


@pytest.mark.django_db
def test_migration_changes_nothing_while_another_command_identifies_files(
    siegfried_command: IDCommand,
) -> None:
    # Files are identified with the first enabled command by description: the
    # Siegfried command, which comes before the revision made on the site.
    revision = command(FIDO_163_REVISION_CMD_UUID)
    create_command(
        "Local Fido", SITE_SCRIPT, revision.tool, replaces=revision, enabled=True
    )

    run_migration()

    fido_164 = command(FIDO_164_CMD_UUID)
    assert (fido_164.replaces_id, fido_164.script) == (
        UUID(FIDO_163_ORIGINAL_CMD_UUID),
        USR_LIB_SCRIPT,
    )
    assert enabled_commands() == [
        (SIEGFRIED_1115, SIEGFRIED_SCRIPT),
        ("Local Fido", SITE_SCRIPT),
    ]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "other_command",
    [FILE_EXTENSION, FIDO_164],
    ids=["before the 1.6.4 command", "named as the 1.6.4 command"],
)
def test_migration_changes_nothing_when_another_command_would_identify_files(
    fido_commands: None, other_command: str
) -> None:
    # Files are identified with the revision made on the site, the first
    # enabled command by description. The 1.6.4 command would take its place,
    # but the other enabled command does not come after that one.
    revision = command(FIDO_163_REVISION_CMD_UUID)
    create_command("Fido", SITE_SCRIPT, revision.tool, replaces=revision, enabled=True)
    create_command(other_command, OTHER_SCRIPT, revision.tool, enabled=True)

    run_migration()

    fido_164 = command(FIDO_164_CMD_UUID)
    assert (fido_164.replaces_id, fido_164.script) == (
        UUID(FIDO_163_ORIGINAL_CMD_UUID),
        USR_LIB_SCRIPT,
    )
    assert enabled_commands() == [("Fido", SITE_SCRIPT), (other_command, OTHER_SCRIPT)]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "replaced",
    [FIDO_163_REVISION_CMD_UUID, None],
    ids=["the 1.6.3 revision", "no command"],
)
def test_migration_changes_nothing_when_the_164_command_does_not_replace_the_original(
    fido_commands: None, replaced: str | None
) -> None:
    replaces = command(replaced) if replaced is not None else None
    IDCommand.objects.filter(uuid=FIDO_164_CMD_UUID).update(replaces=replaces)

    run_migration()

    fido_164 = command(FIDO_164_CMD_UUID)
    assert (fido_164.replaces, fido_164.script) == (replaces, USR_LIB_SCRIPT)


@pytest.mark.django_db
def test_migration_reattaches_the_164_command_to_a_revision_made_on_the_site(
    fido_commands: None,
) -> None:
    revision = command(FIDO_163_REVISION_CMD_UUID)
    site_revision = create_command(
        FIDO_163,
        SITE_SCRIPT,
        revision.tool,
        replaces=revision,
        enabled=True,
        config="MIME",
        script_type="bashScript",
    )

    run_migration()

    fido_164 = command(FIDO_164_CMD_UUID)
    assert (
        fido_164.replaces_id,
        fido_164.config,
        fido_164.script,
        fido_164.script_type,
    ) == (site_revision.uuid, "MIME", SITE_SCRIPT, "bashScript")
    assert enabled_commands() == [(FIDO_164, SITE_SCRIPT)]


@pytest.mark.django_db
def test_migration_follows_the_enabled_revision_of_a_command_replaced_twice(
    fido_commands: None,
) -> None:
    IDCommand.objects.filter(uuid=FIDO_163_REVISION_CMD_UUID).update(enabled=True)
    original = command(FIDO_163_ORIGINAL_CMD_UUID)
    create_command(FIDO_163, SITE_SCRIPT, original.tool, replaces=original)

    run_migration()

    assert command(FIDO_164_CMD_UUID).replaces_id == UUID(FIDO_163_REVISION_CMD_UUID)


@pytest.mark.django_db
def test_migration_follows_the_newest_revision_of_a_command_replaced_twice(
    fido_commands: None,
) -> None:
    original = command(FIDO_163_ORIGINAL_CMD_UUID)
    site_revision = create_command(
        FIDO_163, SITE_SCRIPT, original.tool, replaces=original
    )

    run_migration()

    assert command(FIDO_164_CMD_UUID).replaces_id == site_revision.uuid


@pytest.mark.django_db
def test_migration_does_not_reattach_the_164_command_to_a_command_for_another_tool(
    siegfried_command: IDCommand,
) -> None:
    # The site replaced the Fido command with a command for another tool, which
    # identifies files: it is the first enabled command by description.
    revision = command(FIDO_163_REVISION_CMD_UUID)
    site_command = create_command(
        DROID, SITE_SCRIPT, IDTool.objects.create(), replaces=revision, enabled=True
    )

    run_migration()

    fido_164 = command(FIDO_164_CMD_UUID)
    assert (fido_164.replaces, fido_164.script) == (None, PACKAGE_SCRIPT)
    site_command.refresh_from_db()
    assert site_command.replaces_id == revision.uuid
    assert enabled_commands() == [
        (DROID, SITE_SCRIPT),
        (SIEGFRIED_1115, SIEGFRIED_SCRIPT),
    ]


@pytest.mark.django_db
def test_migration_does_not_disable_a_command_for_another_tool(
    fido_commands: None,
) -> None:
    # The site replaced the Fido command with a command for another tool, and
    # that one with a Fido command again. Both are enabled, and the Fido
    # command identifies files: it is the first one by description.
    revision = command(FIDO_163_REVISION_CMD_UUID)
    other_command = create_command(
        "Local tool",
        OTHER_SCRIPT,
        IDTool.objects.create(),
        replaces=revision,
        enabled=True,
    )
    site_revision = create_command(
        "Fido", SITE_SCRIPT, revision.tool, replaces=other_command, enabled=True
    )

    run_migration()

    assert command(FIDO_164_CMD_UUID).replaces_id == site_revision.uuid
    assert enabled_commands() == [
        (FIDO_164, SITE_SCRIPT),
        ("Local tool", OTHER_SCRIPT),
    ]

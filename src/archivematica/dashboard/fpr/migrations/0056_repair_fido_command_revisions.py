"""Two commands are named "Identify using Fido 1.6.3rc1". The original one has
a script that fails: it looks for the format extensions file under /usr/lib.
Its revision, which replaces it, has a script that loads that file from the
installed package.

As the migration finds them, the "Identify using Fido 1.6.4rc1" command also
replaces the original, and has a copy of its failing script. In the diagrams
of this module, each command points at the one it replaces:

    1.6.3 (original) <-- 1.6.3 (revision)
      ^
      +----------------- 1.6.4

Nothing replaces the working 1.6.3 revision or the 1.6.4 command, so the
dashboard lists both as current.

The goal of this migration is to reattach the 1.6.4 command to the working
1.6.3 revision instead of the original, and give it that revision's script:

    1.6.3 (original) <-- 1.6.3 (revision) <-- 1.6.4
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from django.apps.registry import Apps
from django.db import migrations
from django.db.backends.base.schema import BaseDatabaseSchemaEditor

if TYPE_CHECKING:
    from archivematica.dashboard.fpr.models import IDCommand

FIDO_163_ORIGINAL_CMD_UUID = "4ab42bc8-1537-4fa9-9c54-e454f2c5dcb7"
FIDO_164_CMD_UUID = "c5fa04a8-aae6-430e-bec6-8922341348ab"
FIDO_164_CMD_DESCRIPTION = "Identify using Fido 1.6.4rc1"


def normalized(script: str) -> str:
    """Return the script without the differences that saving it unchanged in
    the dashboard makes: browsers submit CRLF line endings and the form strips
    the surrounding whitespace.
    """
    return script.replace("\r\n", "\n").strip()


def next_fido_163_revision(
    idcommand: type[IDCommand], command: IDCommand
) -> IDCommand | None:
    """Return the revision that replaces the command, if there is one.

    The 1.6.4 command does not count: it replaces the original 1.6.3 command
    too, but it is the command to reattach, not one of the 1.6.3 revisions.

    When several revisions replace the command, the enabled one is returned,
    or else the newest.
    """
    return (
        idcommand.objects.filter(replaces=command)
        .exclude(uuid=FIDO_164_CMD_UUID)
        .order_by("-enabled", "-pk")
        .first()
    )


def find_fido_163_revisions(
    idcommand: type[IDCommand], fido_163: IDCommand
) -> list[IDCommand]:
    """Return the revisions of the 1.6.3 command that are still Fido commands,
    from the original to the current one.

    The revisions are followed from the original to the last one, which a site
    may have added. The ones that are still Fido commands use the tool of the
    original. A command for another tool is left out, so that the 1.6.4 command
    does not take its script or its place.
    """
    revisions = [fido_163]
    previous = fido_163
    while (revision := next_fido_163_revision(idcommand, previous)) is not None:
        if revision.tool_id == fido_163.tool_id:
            revisions.append(revision)
        previous = revision
    return revisions


def reattach_fido_164(
    idcommand: type[IDCommand], fido_163_revisions: list[IDCommand]
) -> None:
    """Reattach the 1.6.4 command to the current 1.6.3 revision, which it then
    replaces instead of the original. The Fido command gets a single line of
    revisions and the dashboard lists only the 1.6.4 command.

    A site may have replaced the current 1.6.3 revision with a command for
    another tool. That command stays the last revision of the line, and the
    1.6.4 command replaces no command:

        1.6.3 (original) <-- 1.6.3 (revision) <-- command for another tool

        1.6.4
    """
    current_fido_163_revision = fido_163_revisions[-1]
    replaced = next_fido_163_revision(idcommand, current_fido_163_revision) is not None
    idcommand.objects.filter(uuid=FIDO_164_CMD_UUID).update(
        replaces=None if replaced else current_fido_163_revision
    )


def fido_164_was_edited_or_revised(
    idcommand: type[IDCommand], fido_164: IDCommand, fido_163: IDCommand
) -> bool:
    """Return whether the 1.6.4 command was edited or revised in the dashboard
    since the 0055_update_idtools migration created it.

    That migration creates it as "Identify using Fido 1.6.4rc1", with the tool
    and the settings of the original 1.6.3 command, so it was edited if any of
    those differ. Nothing replaces a newly created command, so it was revised
    if another command replaces it.
    """
    edited = (
        fido_164.description != FIDO_164_CMD_DESCRIPTION
        or fido_164.tool_id != fido_163.tool_id
        or fido_164.config != fido_163.config
        or fido_164.script_type != fido_163.script_type
        or normalized(fido_164.script) != normalized(fido_163.script)
    )
    revised = idcommand.objects.filter(replaces=fido_164).exists()
    return edited or revised


def another_command_would_identify_files(
    idcommand: type[IDCommand], fido_164: IDCommand, fido_163_revisions: list[IDCommand]
) -> bool:
    """Return whether the current 1.6.3 revision is enabled while another
    command identifies files, or would do so with the 1.6.4 command in
    its place.

    Files are identified with the first enabled command by description. An
    enabled current 1.6.3 revision gives up its place only if the same script
    keeps identifying files: no enabled command comes before it, and the 1.6.4
    command comes before the commands that stay enabled.
    """
    current_fido_163_revision = fido_163_revisions[-1]
    enabled = idcommand.objects.filter(enabled=True)
    staying_enabled = enabled.exclude(uuid=FIDO_164_CMD_UUID).exclude(
        uuid__in=[command.uuid for command in fido_163_revisions]
    )
    return current_fido_163_revision.enabled and (
        enabled.filter(description__lt=current_fido_163_revision.description).exists()
        or staying_enabled.filter(description__lte=fido_164.description).exists()
    )


def make_fido_164_take_over(
    idcommand: type[IDCommand], fido_164: IDCommand, fido_163_revisions: list[IDCommand]
) -> None:
    """Make the 1.6.4 command take over from the current 1.6.3 revision, as a
    command that replaces another in the dashboard does: it takes the settings
    and the rules of that revision and, when that revision is enabled, its
    place. The settings include the script, which takes the place of the
    failing copy.
    """
    current_fido_163_revision = fido_163_revisions[-1]
    idcommand.objects.filter(uuid=FIDO_164_CMD_UUID).update(
        config=current_fido_163_revision.config,
        script=current_fido_163_revision.script,
        script_type=current_fido_163_revision.script_type,
    )
    current_fido_163_revision.idrule_set.update(command=fido_164)
    if current_fido_163_revision.enabled:
        idcommand.objects.filter(
            uuid__in=[command.uuid for command in fido_163_revisions]
        ).update(enabled=False)
        idcommand.objects.filter(uuid=FIDO_164_CMD_UUID).update(enabled=True)


def data_migration_up(apps: Apps, schema_editor: BaseDatabaseSchemaEditor) -> None:
    idcommand = apps.get_model("fpr", "IDCommand")
    fido_164 = idcommand.objects.get(uuid=FIDO_164_CMD_UUID)
    fido_163 = idcommand.objects.get(uuid=FIDO_163_ORIGINAL_CMD_UUID)

    # This migration only makes changes while the 1.6.4 command still replaces
    # the original 1.6.3 command, which is how the 0055_update_idtools
    # migration creates it. Otherwise there is nothing to repair.
    if fido_164.replaces_id != fido_163.uuid:
        return

    # The 1.6.3 revisions go from the original to the current one, which is
    # the newest that is still a Fido command.
    fido_163_revisions = find_fido_163_revisions(idcommand, fido_163)

    # The site's commands are left as they are when the 1.6.4 command was
    # edited or revised in the dashboard, or when it cannot take the place of
    # an enabled 1.6.3 revision without another command identifying files.
    if fido_164_was_edited_or_revised(
        idcommand, fido_164, fido_163
    ) or another_command_would_identify_files(idcommand, fido_164, fido_163_revisions):
        return

    reattach_fido_164(idcommand, fido_163_revisions)

    # The dashboard no longer lists the current 1.6.3 revision, so the 1.6.4
    # command takes over from it: it gets that revision's script and, when
    # that revision is enabled, its place.
    make_fido_164_take_over(idcommand, fido_164, fido_163_revisions)


class Migration(migrations.Migration):
    dependencies = [("fpr", "0055_update_idtools")]
    operations = [migrations.RunPython(data_migration_up, migrations.RunPython.noop)]

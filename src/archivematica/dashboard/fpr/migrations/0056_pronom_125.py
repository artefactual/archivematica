from django.db import migrations


def data_migration_up(apps, schema_editor):
    Format = apps.get_model("fpr", "Format")
    FormatVersion = apps.get_model("fpr", "FormatVersion")
    IDRule = apps.get_model("fpr", "IDRule")

    Format.objects.create(
        description="""ForTheRecord TRM Audio""",
        group_id="c94ce0e6-c275-4c09-b802-695a18b7bf2a",
        uuid="234d29a8-1293-4059-9443-0445ffc0e318",
    )
    FormatVersion.objects.create(
        format_id="234d29a8-1293-4059-9443-0445ffc0e318",
        pronom_id="fmt/2105",
        description="""ForTheRecord TRM Audio""",
        version="None",
        uuid="adba0606-b627-4a19-86b1-1dba7d78bac1",
    )
    IDRule.objects.create(
        format_id="adba0606-b627-4a19-86b1-1dba7d78bac1",
        command_id="8546b624-7894-4201-8df6-f239d5e0d5ba",
        command_output=".trm",
    )

    Format.objects.create(
        description="""FictionBook eBook""",
        group_id="57361413-1c3b-405d-a9c0-7d3ea381090e",
        uuid="5a31f1b9-e825-4e95-9fe5-31110abe159a",
    )
    FormatVersion.objects.create(
        format_id="5a31f1b9-e825-4e95-9fe5-31110abe159a",
        pronom_id="fmt/2106",
        description="""FictionBook eBook v.2""",
        version="2",
        uuid="11f11321-107b-49eb-a37f-c1be5b900f02",
    )
    IDRule.objects.create(
        format_id="11f11321-107b-49eb-a37f-c1be5b900f02",
        command_id="8546b624-7894-4201-8df6-f239d5e0d5ba",
        command_output=".fb2",
    )

    Format.objects.create(
        description="""Aseprite Sprite""",
        group_id="be86edbf-f62c-431f-b549-300d23c7cd0d",
        uuid="987f8d3d-489b-4fe0-903a-c9cc82cf1cce",
    )
    FormatVersion.objects.create(
        format_id="987f8d3d-489b-4fe0-903a-c9cc82cf1cce",
        pronom_id="fmt/2107",
        description="""Aseprite Sprite""",
        version="None",
        uuid="e170fc31-880d-4f93-a39e-460792303028",
    )
    IDRule.objects.create(
        format_id="e170fc31-880d-4f93-a39e-460792303028",
        command_id="8546b624-7894-4201-8df6-f239d5e0d5ba",
        command_output=".aseprite",
    )

    Format.objects.create(
        description="""FAB2 Book Container""",
        group_id="00abbdd0-51b3-4162-b93a-45deb4ed8654",
        uuid="2d1865ad-460f-463a-b21b-8bf572ad17e6",
    )
    FormatVersion.objects.create(
        format_id="2d1865ad-460f-463a-b21b-8bf572ad17e6",
        pronom_id="fmt/2108",
        description="""FAB2 Book Container""",
        version="0.2",
        uuid="2b446149-40e1-4e72-9efd-e9c5dfb0ff88",
    )
    IDRule.objects.create(
        format_id="2b446149-40e1-4e72-9efd-e9c5dfb0ff88",
        command_id="8546b624-7894-4201-8df6-f239d5e0d5ba",
        command_output=".fab",
    )

    Format.objects.create(
        description="""Clock RINEX File Format""",
        group_id="57361413-1c3b-405d-a9c0-7d3ea381090e",
        uuid="9f4d64c7-29b3-44f3-bdbd-50fa64ee6ecf",
    )
    FormatVersion.objects.create(
        format_id="9f4d64c7-29b3-44f3-bdbd-50fa64ee6ecf",
        pronom_id="fmt/2109",
        description="""Clock RINEX File Format 2.0""",
        version="2.0",
        uuid="1eda9595-f1bc-4cc3-9029-0b1bb8dfa986",
    )
    IDRule.objects.filter(command_output=".clk").delete()

    Format.objects.create(
        description="""Clock RINIEX File Format""",
        group_id="57361413-1c3b-405d-a9c0-7d3ea381090e",
        uuid="0f707090-35a6-4018-8975-f9d39f0351a8",
    )
    FormatVersion.objects.create(
        format_id="0f707090-35a6-4018-8975-f9d39f0351a8",
        pronom_id="fmt/2110",
        description="""Clock RINEX File Format 3.0""",
        version="3.0",
        uuid="6b9d851b-e39a-4d8d-8701-a5755737f0d4",
    )
    IDRule.objects.create(
        format_id="6b9d851b-e39a-4d8d-8701-a5755737f0d4",
        command_id="8546b624-7894-4201-8df6-f239d5e0d5ba",
        command_output=".clk",
    )

    Format.objects.create(
        description="""LabVIEW Virtual Instrument File Format""",
        group_id="9c183a8f-89b7-47cc-a6ba-4ed038cf63d5",
        uuid="96c033a3-db76-4d06-9b29-562c686a4584",
    )
    FormatVersion.objects.create(
        format_id="96c033a3-db76-4d06-9b29-562c686a4584",
        pronom_id="fmt/2111",
        description="""LabVIEW Virtual Instrument 3.0""",
        version="3.0",
        uuid="75c0312a-d4a0-4cbb-b3a6-04cf5c821f9f",
    )
    IDRule.objects.create(
        format_id="75c0312a-d4a0-4cbb-b3a6-04cf5c821f9f",
        command_id="8546b624-7894-4201-8df6-f239d5e0d5ba",
        command_output=".vi",
    )

    Format.objects.create(
        description="""NumPy Format""",
        group_id="9c183a8f-89b7-47cc-a6ba-4ed038cf63d5",
        uuid="fa464285-91f8-4552-be02-327afcd18650",
    )
    FormatVersion.objects.create(
        format_id="fa464285-91f8-4552-be02-327afcd18650",
        pronom_id="fmt/2112",
        description="""NumPy""",
        version="None",
        uuid="eab47439-c2ea-4c12-a705-78c430f3bb9c",
    )
    IDRule.objects.create(
        format_id="eab47439-c2ea-4c12-a705-78c430f3bb9c",
        command_id="8546b624-7894-4201-8df6-f239d5e0d5ba",
        command_output=".npy",
    )

    Format.objects.create(
        description="""TIGER/Line ASCII""",
        group_id="00abbdd0-51b3-4162-b93a-45deb4ed8654",
        uuid="783bc1c6-e50e-41a7-98f0-fcdfd0ac4366",
    )
    FormatVersion.objects.create(
        format_id="783bc1c6-e50e-41a7-98f0-fcdfd0ac4366",
        pronom_id="fmt/2113",
        description="""Tiger/Line ASCII 1989-2006""",
        version="1989-2006",
        uuid="1a146b99-efb5-4087-88b5-179728a8b341",
    )
    IDRule.objects.filter(command_output=".zip").delete()

    Format.objects.create(
        description="""TIGER/ Line Shapefile""",
        group_id="00abbdd0-51b3-4162-b93a-45deb4ed8654",
        uuid="3a1a28a3-c6a8-4f8d-aed6-656d915a336a",
    )
    FormatVersion.objects.create(
        format_id="3a1a28a3-c6a8-4f8d-aed6-656d915a336a",
        pronom_id="fmt/2114",
        description="""TIGER/Line Shapefile 2007""",
        version="",
        uuid="f87b8fe0-b7d0-41b6-bc71-fabfa160b33a",
    )
    IDRule.objects.create(
        format_id="f87b8fe0-b7d0-41b6-bc71-fabfa160b33a",
        command_id="8546b624-7894-4201-8df6-f239d5e0d5ba",
        command_output=".zip",
    )

    Format.objects.create(
        description="""HALO Photonics Doppler LiDAR File Format""",
        group_id="57361413-1c3b-405d-a9c0-7d3ea381090e",
        uuid="40c721c0-527a-4a10-91e6-4301659ca40a",
    )
    FormatVersion.objects.create(
        format_id="40c721c0-527a-4a10-91e6-4301659ca40a",
        pronom_id="fmt/2115",
        description="""HALO Photonics Doppler LiDAR File Format""",
        version="None",
        uuid="8d5b36de-1cd2-465f-b901-d65b40aa68b4",
    )
    IDRule.objects.create(
        format_id="8d5b36de-1cd2-465f-b901-d65b40aa68b4",
        command_id="8546b624-7894-4201-8df6-f239d5e0d5ba",
        command_output=".hpl",
    )

    Format.objects.create(
        description="""Hugin Project File""",
        group_id="57361413-1c3b-405d-a9c0-7d3ea381090e",
        uuid="7a44d836-d85d-4624-be3b-278614b25867",
    )
    FormatVersion.objects.create(
        format_id="7a44d836-d85d-4624-be3b-278614b25867",
        pronom_id="fmt/2116",
        description="""Hugin Project File""",
        version="2.0",
        uuid="3d30bef4-8f07-4d28-8b3e-993ff0d5cb49",
    )
    IDRule.objects.create(
        format_id="3d30bef4-8f07-4d28-8b3e-993ff0d5cb49",
        command_id="8546b624-7894-4201-8df6-f239d5e0d5ba",
        command_output=".pto",
    )

    Format.objects.create(
        description="""Address Event DATa Format""",
        group_id="9c183a8f-89b7-47cc-a6ba-4ed038cf63d5",
        uuid="91137351-4752-4f5e-a211-68bed0b89948",
    )
    FormatVersion.objects.create(
        format_id="91137351-4752-4f5e-a211-68bed0b89948",
        pronom_id="fmt/2117",
        description="""Address Event DATa Format 4.0""",
        version="None",
        uuid="c12fda31-b558-4c6c-84a2-5e275bf92324",
    )
    IDRule.objects.create(
        format_id="c12fda31-b558-4c6c-84a2-5e275bf92324",
        command_id="8546b624-7894-4201-8df6-f239d5e0d5ba",
        command_output=".aedat4",
    )

    Format.objects.create(
        description="""FASTAQ""",
        group_id="57361413-1c3b-405d-a9c0-7d3ea381090e",
        uuid="00a28275-e153-4258-9d27-1a4fbfa96021",
    )
    FormatVersion.objects.create(
        format_id="00a28275-e153-4258-9d27-1a4fbfa96021",
        pronom_id="fmt/2118",
        description="""FASTQ""",
        version="None",
        uuid="49aa8c9d-aeaf-4e74-a117-96cf3c09aa33",
    )
    IDRule.objects.create(
        format_id="49aa8c9d-aeaf-4e74-a117-96cf3c09aa33",
        command_id="8546b624-7894-4201-8df6-f239d5e0d5ba",
        command_output=".fastq",
    )


class Migration(migrations.Migration):
    dependencies = [("fpr", "0055_update_idtools")]
    operations = [migrations.RunPython(data_migration_up, migrations.RunPython.noop)]

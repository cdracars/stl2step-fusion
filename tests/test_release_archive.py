import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
from verify_release_archive import verify_archive


class ReleaseArchiveTests(unittest.TestCase):
    def test_accepts_repository_addin_with_bundled_engine(self):
        root = Path(__file__).parents[1]
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "release.zip"
            with zipfile.ZipFile(archive, "w") as bundle:
                for name in ("LICENSE", "LICENSE.stl2step", "README.md",
                             "THIRD_PARTY_NOTICES.md", "config/engine-release.json"):
                    bundle.write(root / name, name)
                for source in (root / "Stl2StepFusion").glob("*"):
                    if source.is_file():
                        bundle.write(source, source.relative_to(root).as_posix())
                bundle.writestr("Stl2StepFusion/bin/windows-x86_64/stl2step.exe", "test")
                bundle.writestr("Stl2StepFusion/bin/windows-x86_64/TKernel.dll", "test")
            verify_archive(archive)

    def test_accepts_complete_archive(self):
        files = [
            "LICENSE", "LICENSE.stl2step", "README.md", "THIRD_PARTY_NOTICES.md",
            "config/engine-release.json", "Stl2StepFusion/Stl2StepFusion.manifest",
            "Stl2StepFusion/Stl2StepFusion.py", "Stl2StepFusion/engine.py",
            "Stl2StepFusion/bin/windows-x86_64/stl2step.exe",
            "Stl2StepFusion/bin/windows-x86_64/TKernel.dll",
        ]
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "release.zip"
            with zipfile.ZipFile(archive, "w") as bundle:
                for name in files:
                    bundle.writestr(name, "test")
            verify_archive(archive)

    def test_rejects_missing_runtime(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "release.zip"
            with zipfile.ZipFile(archive, "w") as bundle:
                bundle.writestr("LICENSE", "test")
            with self.assertRaises(ValueError):
                verify_archive(archive)


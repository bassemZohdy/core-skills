"""The Claude plugin directory edition is generated from plugin/ and must be current."""
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


class DirectoryEdition(unittest.TestCase):
    def test_committed_edition_matches_a_fresh_build(self):
        run = subprocess.run([sys.executable, str(ROOT / 'scripts' / 'build_claude_directory.py'), '--check'],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_edition_has_the_listing_icon_and_no_other_platform_manifest(self):
        edition = ROOT / 'directory' / 'claude' / 'reasoning-skills'
        self.assertTrue((edition / '.claude-plugin' / 'icon.png').is_file())
        for name in ('.codex-plugin', '.cursor-plugin', '.antigravity-plugin', 'plugin.json'):
            self.assertFalse((edition / name).exists(), name)


if __name__ == '__main__':
    unittest.main()

"""Tests for the Open Marketing Factory skills and scripts. Run: python3 -m unittest discover tests"""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
CAMPAIGN = SKILLS / "marketing-manager" / "scripts" / "campaign.py"
CHECK = SKILLS / "mf-brand-reviewer" / "scripts" / "check_copy.py"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def run(*args, cwd=None):
    return subprocess.run([sys.executable, *map(str, args)], cwd=cwd, capture_output=True, text=True)


def front_matter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
    assert m, f"{path} has no front matter"
    fields = {}
    for line in m.group(1).splitlines():
        key, _, val = line.partition(":")
        fields[key.strip()] = val.strip()
    return fields, text


class SkillStructure(unittest.TestCase):
    def test_every_skill_has_valid_front_matter(self):
        dirs = sorted(p for p in SKILLS.iterdir() if p.is_dir())
        self.assertEqual(len(dirs), 15)
        for d in dirs:
            fields, text = front_matter(d / "SKILL.md")
            self.assertEqual(fields.get("name"), d.name, d)
            self.assertRegex(d.name, NAME_RE)
            self.assertLessEqual(len(d.name), 64)
            desc = fields.get("description", "")
            self.assertTrue(20 < len(desc) <= 1024, f"{d.name} description length {len(desc)}")
            self.assertNotIn("<", desc)
            self.assertLess(len(text.splitlines()), 500, d.name)

    def test_roles_point_back_to_manager(self):
        for d in SKILLS.glob("mf-*"):
            desc = front_matter(d / "SKILL.md")[0]["description"]
            self.assertTrue(desc.startswith("Open Marketing Factory role."), d.name)
            self.assertIn("marketing-manager", desc, d.name)

    def test_manager_lists_every_role(self):
        manager = (SKILLS / "marketing-manager" / "SKILL.md").read_text(encoding="utf-8")
        for d in SKILLS.glob("mf-*"):
            self.assertIn(f"`{d.name}`", manager, d.name)

    def test_referenced_files_exist(self):
        mm = SKILLS / "marketing-manager"
        for rel in re.findall(r"`((?:references|templates)/[\w./-]+)`", (mm / "SKILL.md").read_text()):
            self.assertTrue((mm / rel).exists(), rel)

    def test_manifests_parse(self):
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
        self.assertEqual(plugin["name"], market["plugins"][0]["name"])


class CampaignScript(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_init_requires_setup(self):
        r = run(CAMPAIGN, "--root", self.root, "init", "x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("setup", r.stderr)

    def test_full_flow(self):
        self.assertEqual(run(CAMPAIGN, "--root", self.root, "setup").returncode, 0)
        ws = self.root / "marketing"
        for rel in ("factory.md", "connectors.md", "brand/voice.md", "brand/banned-terms.txt", "campaigns"):
            self.assertTrue((ws / rel).exists(), rel)
        # setup never overwrites
        (ws / "brand" / "voice.md").write_text("ours")
        run(CAMPAIGN, "--root", self.root, "setup")
        self.assertEqual((ws / "brand" / "voice.md").read_text(), "ours")

        cid = run(CAMPAIGN, "--root", self.root, "init", "SMS API Launch!").stdout.strip()
        self.assertRegex(cid, r"^\d{4}-\d{2}-\d{2}-sms-api-launch$")
        cdir = ws / "campaigns" / cid
        self.assertIn("SMS API Launch!", (cdir / "brief.md").read_text())
        self.assertNotIn("{{", (cdir / "brief.md").read_text())
        cid2 = run(CAMPAIGN, "--root", self.root, "init", "SMS API Launch!").stdout.strip()
        self.assertEqual(cid2, cid + "-2")

        self.assertEqual(run(CAMPAIGN, "--root", self.root, "log", cid, "mf-copywriter", "drafted").returncode, 0)
        self.assertEqual(run(CAMPAIGN, "--root", self.root, "status", cid, "approved").returncode, 0)
        self.assertNotEqual(run(CAMPAIGN, "--root", self.root, "status", cid, "shipped").returncode, 0)
        journal = (cdir / "journal.md").read_text()
        self.assertIn("mf-copywriter | drafted", journal)
        self.assertIn("STATE -> approved", journal)
        self.assertIn(cid, run(CAMPAIGN, "--root", self.root, "list").stdout)


class CheckCopy(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.banned = self.dir / "banned.txt"
        self.banned.write_text("# comment\nbest-in-class\nrevolutionary\n")

    def tearDown(self):
        self.tmp.cleanup()

    def check(self, text, *flags):
        f = self.dir / "copy.md"
        f.write_text(text)
        r = run(CHECK, f, "--banned", self.banned, "--json", *flags)
        return r.returncode, json.loads(r.stdout)

    def levels(self, out, check):
        return [f["level"] for f in out["findings"] if f["check"] == check]

    def test_clean_copy_passes(self):
        code, out = self.check("Send your first SMS in five minutes. https://example.com/docs?utm_source=x", "--channel", "x")
        self.assertEqual(code, 0, out)

    def test_x_limit_and_url_weight(self):
        long_url = "https://example.com/" + "a" * 200
        code, out = self.check("Short text " + long_url, "--channel", "x")
        self.assertEqual(code, 0, out)  # URL counts as 23
        code, out = self.check("a" * 281, "--channel", "x")
        self.assertEqual(code, 1)
        self.assertIn("fail", self.levels(out, "length"))

    def test_banned_term_whole_word(self):
        code, out = self.check("Our Best-in-Class API")
        self.assertEqual(code, 1)
        code, out = self.check("A notbest-in-classy word")
        self.assertEqual(code, 0, out)

    def test_placeholders_fail(self):
        for text in ("Hi {{first_name}}", "Price: TBD", "[insert quote here]"):
            self.assertEqual(self.check(text)[0], 1, text)

    def test_unsourced_number_warns(self):
        code, out = self.check("We cut latency by 40% for most teams.")
        self.assertEqual(code, 0)
        self.assertIn("warn", self.levels(out, "unsourced-number"))
        code, out = self.check("We cut latency by 40% ([report](https://example.com/r)).")
        self.assertEqual(self.levels(out, "unsourced-number"), [])

    def test_character_disclosure(self):
        self.assertEqual(self.check("Hey devs, try this!", "--character")[0], 1)
        self.assertEqual(self.check("Hey devs, try this! (AI character by Acme)", "--character")[0], 0)

    def test_sponsored_disclosure(self):
        self.assertEqual(self.check("Loving this API", "--sponsored")[0], 1)
        self.assertEqual(self.check("Loving this API #ad", "--sponsored")[0], 0)

    def test_split_checks_each_post(self):
        code, out = self.check("first post\n---\n" + "b" * 300 + "\n---\nthird", "--channel", "x", "--split")
        self.assertEqual(code, 1)
        self.assertEqual(sum(1 for f in out["findings"] if f["check"] == "length"), 3)

    def test_missing_banned_file_is_reported_not_silent(self):
        f = self.dir / "c.md"
        f.write_text("hello")
        r = run(CHECK, f, "--banned", self.dir / "nope.txt")
        self.assertIn("NOT run", r.stdout)


if __name__ == "__main__":
    unittest.main()

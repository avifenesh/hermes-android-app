"""Skills HTTP catalog regression against the installed Hermes API.

Run directly with Hermes' managed Python. Uses a disposable home and real
skill discovery; no gateway, provider calls or live skill state are touched.
"""
import atexit
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
# Its own Hermes root outside ~/.hermes; may relaunch once into Hermes' dependency environment.
from isolated_home import enter  # noqa: E402
_HOME = enter("skills-")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "server"))

from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer
from mobile import control as C


class SkillsCatalogIntegration(unittest.IsolatedAsyncioTestCase):
    async def test_catalog_includes_enabled_and_disabled_skills(self):
        home = Path(_HOME.name)
        home.joinpath("config.yaml").write_text(
            "skills:\n  disabled: [fixture-disabled]\n", encoding="utf-8"
        )
        for name in ("fixture-enabled", "fixture-disabled"):
            folder = home / "skills" / "fixtures" / name
            folder.mkdir(parents=True)
            folder.joinpath("SKILL.md").write_text(
                f"---\nname: {name}\ndescription: Synthetic catalog fixture.\n---\n\n# Fixture\n",
                encoding="utf-8",
            )
        app = web.Application()
        C.routes(app.router, None, lambda data, status=200: web.json_response(data, status=status))
        async with TestClient(TestServer(app)) as client:
            response = await client.get("/v1/skills")
            self.assertEqual(response.status, 200, await response.text())
            body = await response.json()
            rows = {row["name"]: row for row in body["skills"]}
            self.assertTrue(rows["fixture-enabled"]["enabled"])
            self.assertFalse(rows["fixture-disabled"]["enabled"])
            self.assertEqual(rows["fixture-enabled"]["description"], "Synthetic catalog fixture.")
            for name in ("fixture-enabled", "fixture-disabled"):
                self.assertIn("usage", rows[name])
                self.assertIn("provenance", rows[name])

    async def test_skill_content_uses_selected_profile(self):
        home = Path(_HOME.name)
        name = "profile-only-fixture"
        folder = home / "profiles" / "other" / "skills" / "fixtures" / name
        folder.mkdir(parents=True)
        folder.parents[2].joinpath("config.yaml").write_text("{}\n", encoding="utf-8")
        folder.joinpath("SKILL.md").write_text(
            f"---\nname: {name}\ndescription: Synthetic profile fixture.\\n---\\n\\n# Other profile\\n",
            encoding="utf-8",
        )
        app = web.Application()
        C.routes(app.router, None, lambda data, status=200: web.json_response(data, status=status))
        async with TestClient(TestServer(app)) as client:
            default = await client.get("/v1/skill", params={"name": name})
            self.assertEqual(default.status, 404, await default.text())
            selected = await client.get("/v1/skill", params={"name": name, "profile": "other"})
            self.assertEqual(selected.status, 200, await selected.text())
            body = await selected.json()
            self.assertEqual(body["name"], name, body)
            self.assertIn("# Other profile", body["content"], body)
            missing = await client.get("/v1/skill", params={"name": name, "profile": "missing"})
            self.assertEqual(missing.status, 404, await missing.text())


if __name__ == "__main__":
    unittest.main(verbosity=2)

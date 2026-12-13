#!/usr/bin/env python3
"""Tests for what sync_patchwork.py does when no series is new, with fake
answers of patchwork and a fake GitHub.

They need no network and no token:

    python3 -m unittest discover -s tests
"""
import os
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sync_patchwork  # noqa: E402
from libs.patchwork import Patchwork  # noqa: E402

SERVER = "https://patchwork.example.com"
NEW_PATCHES = f"{SERVER}/api/patches/?project=395&state=1&archived=false&"


class Answer:
    """What Patchwork._request() returns: a decoded body and the headers."""

    def __init__(self, body, next_url=None):
        self.body = body
        self.headers = {}
        if next_url:
            self.headers["Link"] = f'<{next_url}>; rel="next"'

    def json(self):
        return self.body


def make_pw(answers):
    """A Patchwork object that is not connected to anything: _request()
    hands out the answers by their URL."""
    pw = Patchwork.__new__(Patchwork)
    pw._server = SERVER
    pw._api = "/api"
    pw._project_id = 395
    pw.asked = []

    def request(url):
        pw.asked.append(url)
        answer = answers[url]
        if isinstance(answer, Exception):
            raise answer
        return answer

    pw._request = request
    return pw


def series_url(sid):
    return f"{SERVER}/api/series/{sid}/"


class GetAllTest(unittest.TestCase):

    def test_pages_are_joined(self):
        pw = make_pw({
            NEW_PATCHES: Answer([{"id": 1}, {"id": 2}], SERVER + "/page2"),
            SERVER + "/page2": Answer([{"id": 3}]),
        })
        self.assertEqual(pw.get_patches_by_state(1),
                         [{"id": 1}, {"id": 2}, {"id": 3}])

    def test_empty_list(self):
        pw = make_pw({NEW_PATCHES: Answer([])})
        self.assertEqual(pw.get_patches_by_state(1), [])

    def test_answer_that_is_not_a_list(self):
        for body in ({}, {"detail": "Bad Gateway"}, "", "Bad Gateway",
                     None, 0):
            with self.subTest(body=body):
                pw = make_pw({NEW_PATCHES: Answer(body)})
                with self.assertRaises(ValueError):
                    pw.get_patches_by_state(1)

    def test_later_page_that_is_not_a_list(self):
        pw = make_pw({
            NEW_PATCHES: Answer([{"id": 1}], SERVER + "/page2"),
            SERVER + "/page2": Answer({}),
        })
        with self.assertRaises(ValueError):
            pw.get_patches_by_state(1)


class SeriesByStateTest(unittest.TestCase):

    def test_no_new_patch(self):
        pw = make_pw({NEW_PATCHES: Answer([])})
        self.assertEqual(pw.get_series_by_state(1), [])

    def test_series_of_the_new_patches(self):
        pw = make_pw({
            NEW_PATCHES: Answer([
                {"id": 1, "series": [{"id": 7}]},
                {"id": 2, "series": [{"id": 7}]},
                {"id": 3, "series": []},
                {"id": 4, "series": [{"id": 8}]},
            ]),
            series_url(7): Answer({"id": 7, "name": "seven"}),
            series_url(8): Answer({"id": 8, "name": "eight"}),
        })
        self.assertEqual(pw.get_series_by_state(1),
                         [{"id": 7, "name": "seven"},
                          {"id": 8, "name": "eight"}])
        self.assertEqual(pw.asked,
                         [NEW_PATCHES, series_url(7), series_url(8)])

    def test_patch_without_the_list_of_its_series(self):
        good = {"id": 1, "series": [{"id": 7}]}
        for bad in ({"id": 2}, {"id": 2, "series": None},
                    {"id": 2, "series": {}}, {"id": 2, "series": "7"},
                    "patch", None, 7):
            with self.subTest(patch=bad):
                pw = make_pw({NEW_PATCHES: Answer([good, bad]),
                              series_url(7): Answer({"id": 7})})
                with self.assertRaises(ValueError):
                    pw.get_series_by_state(1)

    def test_patchwork_cannot_be_read(self):
        pw = make_pw({NEW_PATCHES: RuntimeError("GET 502")})
        with self.assertRaises(RuntimeError):
            pw.get_series_by_state(1)


class FakeGithub:
    def __init__(self, prs, fail=()):
        self.prs = prs
        self.fail = fail
        self.closed = []

    def get_prs(self, force=False):
        return list(self.prs)

    def close_pr(self, number):
        if number in self.fail:
            raise RuntimeError("PATCH 502")
        self.closed.append(number)


def make_pr(number, sid=None):
    title = f"[PW_SID:{sid}] the series" if sid else "A change of someone"
    return SimpleNamespace(number=number, title=title)


class SyncTest(unittest.TestCase):
    PRS = (make_pr(1, sid=7), make_pr(2, sid=8), make_pr(3))

    def run_sync(self, new_series, fail=()):
        """Run main() with the given answer of get_series_by_state(), an
        exception included. Returns the fake GitHub and the exit code."""
        gh = self.gh = FakeGithub(self.PRS, fail)

        def get_series_by_state(state):
            self.assertEqual(state, 1)
            if isinstance(new_series, Exception):
                raise new_series
            return new_series

        ci_data = SimpleNamespace(
            gh=gh, src_dir=".",
            pw=SimpleNamespace(get_series_by_state=get_series_by_state),
            config={"space": "user", "space_details": {"user": {}}})
        args = SimpleNamespace(config="config.json", repo="bluez/bluez",
                               src_dir=".", branch="master", space="user",
                               dry_run=False, disable_pr=False)
        code = None
        with mock.patch.multiple(
                sync_patchwork, init_logger=mock.DEFAULT,
                # main() only takes a directory name from it
                tempfile=mock.DEFAULT,
                parse_args=mock.Mock(return_value=args),
                check_args=mock.Mock(return_value=True),
                Context=mock.Mock(return_value=ci_data),
                # The series themselves are not the subject here
                run_series=mock.Mock(return_value=0)):
            try:
                sync_patchwork.main()
            except SystemExit as e:
                code = e.code
        return gh, code

    def test_no_new_series(self):
        gh, code = self.run_sync([])
        self.assertEqual(gh.closed, [1, 2])
        self.assertIn(code, (None, 0))

    def test_pr_of_a_new_series_is_kept(self):
        gh, code = self.run_sync([{"id": 8, "name": "eight"}])
        self.assertEqual(gh.closed, [1])
        self.assertIn(code, (None, 0))

    def test_all_series_new(self):
        gh, code = self.run_sync([{"id": 7}, {"id": 8}])
        self.assertEqual(gh.closed, [])
        self.assertIn(code, (None, 0))

    def test_unreadable_answer_closes_nothing(self):
        for error in (ValueError("not a list"), RuntimeError("GET 502")):
            with self.subTest(error=error):
                with self.assertRaises(type(error)):
                    self.run_sync(error)
                self.assertEqual(self.gh.closed, [])

    def test_failed_close_does_not_stop_the_others(self):
        gh, code = self.run_sync([], fail=(1,))
        self.assertEqual(gh.closed, [2])
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)

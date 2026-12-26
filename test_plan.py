import unittest

import plan


class PlanTests(unittest.TestCase):
    depends = plan.dependencies({
        "utils": {"gcc"}, "wire": {"utils"}, "land": {"utils", "wire-scanner", "land"},
        "lock": {"utils"}, "land-tools": {"land-tools"}, "app": {"cargo"},
    })

    def test_finds_packages_here_by_their_longest_name(self):
        self.assertEqual(self.depends["land"], {"utils", "wire"})
        self.assertEqual(self.depends["land-tools"], set())

    def test_unrelated_packages_build_apart(self):
        groups = plan.build_groups(self.depends, {"utils", "wire", "land", "app"})
        self.assertCountEqual(groups, [["utils", "wire", "land"], ["app"]])

    def test_a_published_dependency_does_not_join_two_packages(self):
        self.assertCountEqual(plan.build_groups(self.depends, {"land", "lock"}), [["land"], ["lock"]])

    def test_packages_linked_through_a_published_one_stay_in_order(self):
        depends = {"a": set(), "b": {"a"}, "c": {"b"}}
        self.assertEqual(plan.build_groups(depends, {"a", "c"}), [["a", "c"]])

    def test_nothing_to_build(self):
        self.assertEqual(plan.build_groups(self.depends, set()), [])

    def test_reports_reused_packages_whose_spec_changed(self):
        digests = {"utils": "new", "wire": "same", "app": "new", "lock": "new"}
        published = "old  utils\nsame  wire\nold  app\n"
        self.assertEqual(plan.unbumped(digests, published, {"utils", "wire", "lock"}), ["utils"])
        self.assertEqual(plan.unbumped(digests, "", {"utils"}), [])


if __name__ == "__main__":
    unittest.main()

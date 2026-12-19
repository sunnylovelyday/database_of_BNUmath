import pathlib
import tempfile
import unittest

from scripts.build_catalog import build


class CatalogTests(unittest.TestCase):
    def setUp(self):
        temp_root = pathlib.Path(tempfile.gettempdir()).resolve()
        self.tmp = tempfile.TemporaryDirectory(prefix="bnu-catalog-test-", dir=temp_root)
        self.root = pathlib.Path(self.tmp.name).resolve()
        self.assertEqual(self.root.parent, temp_root)
        self.assertTrue(self.root.name.startswith("bnu-catalog-test-"))
        self.addCleanup(self.tmp.cleanup)

    def add(self, name, data=b"file"):
        path = self.root / pathlib.PurePosixPath(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def test_new_and_original_course_layouts(self):
        expected = {
            "考试题目/[1]大一上/[1-1]数学分析1/2025级/期中 #1.pdf": "数学分析1",
            "考试题目/[0]数院转专业题目/真题.pdf": "数院转专业题目",
            "考试题目/[6]选修课/[选5]数论/期末.pdf": "数论",
            "考试题目/[999]研究生阶段题目/李群和李代数(研)/试题.pdf": "李群和李代数(研)",
            "考试题目/数学分析2/旧层级.pdf": "数学分析2",
        }
        for path in expected:
            self.add(path, b"12345")
        self.add("教材答案/参考答案.zip", b"archive")
        self.add("其他资料/讲义.pdf", b"pdf")

        entries = build(self.root)
        by_path = {entry["path"]: entry for entry in entries}
        self.assertEqual(list(by_path), sorted(by_path))
        self.assertEqual(len(entries), len(expected) + 2)
        for path, course in expected.items():
            self.assertEqual(by_path[path]["course"], course)
            self.assertEqual(by_path[path]["category"], "考试题目")
            self.assertEqual(by_path[path]["size"], 5)
        self.assertEqual(by_path["教材答案/参考答案.zip"]["course"], "")
        self.assertEqual(by_path["其他资料/讲义.pdf"]["category"], "其他资料")

    def test_hidden_and_old_directories_are_excluded(self):
        self.add("考试题目/[1]大一上/[1-1]数学分析1/保留.pdf")
        self.add("考试题目/[1]大一上/.DS_Store")
        self.add("考试题目/.cache/排除.pdf")
        self.add("考试题目(旧)/数学分析1/旧卷.pdf")
        self.add("LaTeX源码/考试题目/试题.tex")

        self.assertEqual(
            [entry["path"] for entry in build(self.root)],
            ["考试题目/[1]大一上/[1-1]数学分析1/保留.pdf"],
        )


if __name__ == "__main__":
    unittest.main()

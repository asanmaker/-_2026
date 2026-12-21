import unittest

import main


class TestQueries(unittest.TestCase):
    def test_find_groups_starting_with_a(self):
        departments = [
            main.Department(10, 'Автоматизированные системы'),
            main.Department(20, 'Информационные технологии'),
        ]
        groups = [
            main.StudentGroup(1, 'АИ-22', 22, 10),
            main.StudentGroup(2, 'ИУ5-24', 28, 20),
            main.StudentGroup(3, 'АИ-21', 25, 20),
            main.StudentGroup(4, 'AI-23', 26, 10),
        ]

        self.assertEqual(
            main.find_groups_starting_with_a(groups, departments),
            [
                ('АИ-22', 'Автоматизированные системы'),
                ('АИ-21', 'Информационные технологии'),
            ],
        )

    def test_minimum_students_by_department(self):
        departments = [
            main.Department(10, 'Автоматизированные системы'),
            main.Department(20, 'Прикладная математика'),
            main.Department(30, 'Программная инженерия'),
        ]
        groups = [
            main.StudentGroup(1, 'АИ-21', 25, 10),
            main.StudentGroup(2, 'ПМ-23', 19, 20),
            main.StudentGroup(3, 'АИ-22', 22, 10),
        ]

        self.assertEqual(
            main.minimum_students_by_department(groups, departments),
            [('Прикладная математика', 19), ('Автоматизированные системы', 22)],
        )

    def test_list_group_departments(self):
        departments = [
            main.Department(10, 'Автоматизированные системы'),
            main.Department(20, 'Программная инженерия'),
        ]
        groups = [
            main.StudentGroup(1, 'ПИ-23', 19, 20),
            main.StudentGroup(2, 'АИ-21', 25, 10),
            main.StudentGroup(3, 'АИ-22', 22, 10),
        ]
        links = [
            main.GroupDepartment(1, 10),
            main.GroupDepartment(2, 20),
            main.GroupDepartment(2, 10),
        ]

        self.assertEqual(
            main.list_group_departments(groups, departments, links),
            [
                ('АИ-21', 'Программная инженерия'),
                ('АИ-21', 'Автоматизированные системы'),
                ('ПИ-23', 'Автоматизированные системы'),
            ],
        )


if __name__ == '__main__':
    unittest.main()

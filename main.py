from collections import defaultdict
from operator import itemgetter


class StudentGroup:
    """Студенческая группа"""

    def __init__(self, id, name, students_count, department_id):
        self.id = id
        self.name = name
        self.students_count = students_count
        self.department_id = department_id


class Department:
    """Кафедра"""

    def __init__(self, id, name):
        self.id = id
        self.name = name


class GroupDepartment:
    """Связь группы с кафедрой (многие ко многим)"""

    def __init__(self, group_id, department_id):
        self.group_id = group_id
        self.department_id = department_id


# Список кафедр
departments = [
    Department(1, 'Автоматизированные системы'),
    Department(2, 'Информационные технологии'),
    Department(3, 'Прикладная математика'),
    Department(4, 'Программная инженерия'),
]


# Список студенческих групп
groups = [
    StudentGroup(1, 'АИ-21', 25, 1),
    StudentGroup(2, 'ИУ5-24', 28, 2),
    StudentGroup(3, 'АИ-22', 22, 1),
    StudentGroup(4, 'ПМ-23', 19, 3),
    StudentGroup(5, 'ИУ5-25', 24, 2),
]


# Связь многие ко многим
groups_departments = [
    GroupDepartment(1, 1),
    GroupDepartment(1, 4),
    GroupDepartment(2, 2),
    GroupDepartment(2, 4),
    GroupDepartment(3, 1),
    GroupDepartment(4, 3),
    GroupDepartment(5, 2),
    GroupDepartment(5, 4),
]


def find_groups_starting_with_a(groups, departments):
    """В1. Вернуть группы на кириллическую «А» и их основные кафедры."""
    department_names = {department.id: department.name for department in departments}
    return [
        (group.name, department_names[group.department_id])
        for group in groups
        if group.name.startswith('А') and group.department_id in department_names
    ]


def minimum_students_by_department(groups, departments):
    """В2. Вернуть минимальный размер группы по непустым кафедрам."""
    counts_by_department = defaultdict(list)
    for group in groups:
        counts_by_department[group.department_id].append(group.students_count)

    minima = [
        (department.name, min(counts_by_department[department.id]))
        for department in departments
        if department.id in counts_by_department
    ]
    return sorted(minima, key=itemgetter(1))


def list_group_departments(groups, departments, links):
    """В3. Вернуть связи групп с кафедрами по названию группы."""
    group_names = {group.id: group.name for group in groups}
    department_names = {department.id: department.name for department in departments}
    pairs = [
        (group_names[link.group_id], department_names[link.department_id])
        for link in links
        if link.group_id in group_names and link.department_id in department_names
    ]
    return sorted(pairs, key=itemgetter(0))


def main():
    print('Задание В1')
    print(find_groups_starting_with_a(groups, departments))

    print('\nЗадание В2')
    print(minimum_students_by_department(groups, departments))

    print('\nЗадание В3')
    print(list_group_departments(groups, departments, groups_departments))


if __name__ == '__main__':
    main()

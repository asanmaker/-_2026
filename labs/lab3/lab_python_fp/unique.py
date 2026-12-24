class Unique:
    def __init__(self, items, **kwargs):
        self.items = iter(items)
        self.used = set()
        self.ignore_case = kwargs.get('ignore_case', False)

    def __iter__(self):
        return self

    def __next__(self):
        while True:
            item = next(self.items)
            key = item
            if self.ignore_case and isinstance(item, str):
                key = item.lower()
            if key not in self.used:
                self.used.add(key)
                return item


if __name__ == '__main__':
    data = ['A', 'a', 'b', 'B', 'a', 'A']
    print(list(Unique(data)))
    print(list(Unique(data, ignore_case=True)))
    numbers = (x for x in [1, 1, 3, 2, 3])
    print(list(Unique(numbers)))

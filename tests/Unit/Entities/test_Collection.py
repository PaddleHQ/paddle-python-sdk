from paddle_billing.Entities.Collections.Collection import Collection


class ExampleCollection(Collection):
    @classmethod
    def from_list(cls, data, paginator=None):
        return ExampleCollection(data, paginator)


class FakePaginator:
    def __init__(self, pages):
        self.pages = pages

    @property
    def has_more(self):
        return bool(self.pages)

    def next_page(self):
        return ExampleCollection(self.pages[0], FakePaginator(self.pages[1:]))


def paged_collection():
    return ExampleCollection([1, 2], FakePaginator([[3, 4], [5]]))


def test_iterates_every_page_and_can_be_repeated():
    collection = paged_collection()

    assert list(collection) == [1, 2, 3, 4, 5]
    assert list(collection) == [1, 2, 3, 4, 5]


def test_nested_loops_do_not_move_each_other():
    collection = paged_collection()

    pairs = [(outer, inner) for outer in collection for inner in collection]

    assert pairs == [(outer, inner) for outer in range(1, 6) for inner in range(1, 6)]


def test_membership_check_inside_a_loop_does_not_restart_it():
    collection = paged_collection()
    seen = []

    for item in collection:
        seen.append(item)
        assert 2 in collection
        assert len(seen) <= 5

    assert seen == [1, 2, 3, 4, 5]


def test_next_still_walks_the_collection():
    collection = paged_collection()

    assert [next(collection) for _ in range(5)] == [1, 2, 3, 4, 5]
    assert next(collection, None) is None

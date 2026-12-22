from paddle_billing.Entities.Collections.Collection import Collection


class ItemCollection(Collection[str]):
    @classmethod
    def from_list(cls, data, paginator=None) -> "ItemCollection":
        return cls(list(data), paginator)


class FakePaginator:
    def __init__(self, page: ItemCollection):
        self._page = page
        self.has_more = True
        self.calls = 0

    def next_page(self) -> ItemCollection:
        self.calls += 1
        self.has_more = False
        return self._page


class TestCollection:
    def test_iterator_resumes_after_next_and_loads_the_next_page(self):
        paginator = FakePaginator(ItemCollection(["b", "c"]))
        collection = ItemCollection(["a"], paginator)

        iterator = iter(collection)

        assert next(iterator) == "a"
        assert list(iterator) == ["b", "c"]
        assert paginator.calls == 1

    def test_a_new_loop_starts_again_without_fetching_another_page(self):
        paginator = FakePaginator(ItemCollection(["b", "c"]))
        collection = ItemCollection(["a"], paginator)

        assert list(collection) == ["a", "b", "c"]
        assert list(collection) == ["a", "b", "c"]
        assert paginator.calls == 1

    def test_a_second_iterator_does_not_rewind_the_first(self):
        collection = ItemCollection(["a", "b", "c"])
        first = iter(collection)

        assert next(first) == "a"
        assert list(collection) == ["a", "b", "c"]
        assert list(first) == ["b", "c"]

    def test_nested_loops_walk_every_pair(self):
        collection = ItemCollection(["a", "b"])

        assert [(left, right) for left in collection for right in collection] == [
            ("a", "a"),
            ("a", "b"),
            ("b", "a"),
            ("b", "b"),
        ]

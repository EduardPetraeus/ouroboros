from pipeline import Pipeline


def test_filter_only():
    data = [1, 2, 3, 4, 5]
    result = Pipeline(data).filter(lambda x: x > 3).execute()
    assert result == [4, 5]


def test_transform_only():
    data = [1, 2, 3]
    result = Pipeline(data).transform(lambda x: x * 2).execute()
    assert result == [2, 4, 6]


def test_filter_then_transform():
    data = [1, 2, 3, 4, 5]
    result = (
        Pipeline(data)
        .filter(lambda x: x > 2)
        .transform(lambda x: x * 10)
        .execute()
    )
    assert result == [30, 40, 50]


def test_chained_filters():
    data = [1, 2, 3, 4, 5, 6]
    result = (
        Pipeline(data)
        .filter(lambda x: x > 2)
        .filter(lambda x: x < 6)
        .execute()
    )
    assert result == [3, 4, 5]


def test_chained_transforms():
    data = [1, 2, 3]
    result = (
        Pipeline(data)
        .transform(lambda x: x + 1)
        .transform(lambda x: x * 2)
        .execute()
    )
    assert result == [4, 6, 8]


def test_empty_data():
    assert Pipeline([]).filter(lambda x: x > 0).execute() == []

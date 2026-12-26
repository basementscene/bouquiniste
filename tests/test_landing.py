from bouquiniste.landing import hash_content


def test_same_content_gives_same_hash():
    assert hash_content(b"title,price\nDune,5") == hash_content(b"title,price\nDune,5")


def test_different_content_gives_different_hash():
    assert hash_content(b"title,price\nDune,5") != hash_content(b"title,price\nDune,6")


def test_hash_is_sha256_hex():
    # Known SHA-256 of empty input, so swapping the algorithm by accident fails the test.
    expected = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    assert hash_content(b"") == expected

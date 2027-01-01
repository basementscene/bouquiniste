from datetime import date

import pytest

from bouquiniste.landing import hash_content, land_catalog


def test_same_content_gives_same_hash():
    assert hash_content(b"title,price\nDune,5") == hash_content(b"title,price\nDune,5")


def test_different_content_gives_different_hash():
    assert hash_content(b"title,price\nDune,5") != hash_content(b"title,price\nDune,6")


def test_hash_is_sha256_hex():
    # Known SHA-256 of empty input, so swapping the algorithm by accident fails the test.
    expected = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    assert hash_content(b"") == expected


class FakeBucket:
    def __init__(self):
        self.files = {}

    def blob(self, name):
        return FakeBlob(self, name)


class FakeBlob:
    def __init__(self, bucket, name):
        self.bucket, self.name = bucket, name

    def exists(self):
        return self.name in self.bucket.files

    def upload_from_string(self, content, content_type, if_generation_match):
        self.bucket.files[self.name] = content


NAME = "Books 18-05-2025.xlsx"


def test_old_file_sent_again_is_skipped_without_an_error():
    bucket = FakeBucket()
    assert land_catalog(bucket, NAME, b"books", date(2025, 5, 20), "first") is True
    assert land_catalog(bucket, NAME, b"books", date(2025, 7, 5), "second") is False
    assert len(bucket.files) == 1


def test_corrected_file_with_the_same_name_is_kept_too():
    bucket = FakeBucket()
    land_catalog(bucket, NAME, b"books", date(2025, 5, 20), "first")
    land_catalog(bucket, NAME, b"corrected books", date(2025, 5, 21), "second")
    assert sorted(bucket.files.values()) == [b"books", b"corrected books"]


def test_file_with_an_implausible_date_is_not_stored():
    bucket = FakeBucket()
    with pytest.raises(ValueError):
        land_catalog(bucket, NAME, b"books", date(2025, 7, 5), "first")
    assert bucket.files == {}

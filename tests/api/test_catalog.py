from decimal import Decimal

import allure
import pytest

from tests.support.asserts import assert_status, assert_validation_error

pytestmark = [allure.epic("BookShelf API"), allure.feature("Каталог")]


@allure.title("Каталог: limit за границей 1..100 - ошибка 422 по полю limit")
@pytest.mark.req("BS-8")
@pytest.mark.parametrize("limit", [0, 101])
def test_limit_outside_range_rejected(api, limit):
    response = api.list_books(limit=limit)

    assert_validation_error(response, "limit")


@allure.title("Каталог: цена ровно на границах фильтра - книги в выдаче")
@pytest.mark.req("BS-9")
def test_price_filter_bounds_inclusive(api, books):
    token = books.payload()["title"]
    for price in (100, 200, 300):
        books.book(title=f"{token} {price}", price=price)

    response = api.list_books(search=token, min_price=100, max_price=200, limit=100)

    assert_status(response, 200)
    prices = sorted(Decimal(str(item["price"])) for item in response.json()["items"])
    assert prices == [Decimal("100"), Decimal("200")]


@allure.title("Каталог: min_price == max_price - книга с этой ценой в выдаче")
@pytest.mark.req("BS-9")
def test_price_filter_equal_bounds(api, books):
    token = books.payload()["title"]
    books.book(title=f"{token} mid", price=150)

    response = api.list_books(search=token, min_price=150, max_price=150, limit=100)

    assert_status(response, 200)
    prices = sorted(Decimal(str(item["price"])) for item in response.json()["items"])
    assert prices == [Decimal("150")]


@allure.title("Каталог: только min_price - книги от границы включительно")
@pytest.mark.req("BS-9")
def test_price_filter_min_only(api, books):
    token = books.payload()["title"]
    books.book(title=f"{token} low", price=100)
    books.book(title=f"{token} high", price=200)

    response = api.list_books(search=token, min_price=100, limit=100)

    assert_status(response, 200)
    prices = sorted(Decimal(str(item["price"])) for item in response.json()["items"])
    assert prices == [Decimal("100"), Decimal("200")]


@allure.title("Каталог: только max_price - книги до границы включительно")
@pytest.mark.req("BS-9")
def test_price_filter_max_only(api, books):
    token = books.payload()["title"]
    books.book(title=f"{token} low", price=100)
    books.book(title=f"{token} high", price=200)

    response = api.list_books(search=token, max_price=200, limit=100)

    assert_status(response, 200)
    prices = sorted(Decimal(str(item["price"])) for item in response.json()["items"])
    assert prices == [Decimal("100"), Decimal("200")]


@allure.title("Каталог: шаг за границу - книги вне диапазона не попадают")
@pytest.mark.req("BS-9")
def test_price_filter_step_outside_boundary(api, books):
    token = books.payload()["title"]
    books.book(title=f"{token} low", price=100)
    books.book(title=f"{token} mid", price=150)
    books.book(title=f"{token} high", price=200)

    response = api.list_books(search=token, min_price=101, max_price=199, limit=100)

    assert_status(response, 200)
    prices = sorted(Decimal(str(item["price"])) for item in response.json()["items"])
    assert prices == [Decimal("150")]


@allure.title("Каталог: min > max - пустой список")
@pytest.mark.req("BS-9")
def test_price_filter_invalid_range(api, books):
    response = api.list_books(min_price=200, max_price=100, limit=100)

    assert_status(response, 200)
    assert response.json()["items"] == []

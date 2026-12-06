"""Automated Selenium end-to-end UI tests for Patient, Doctor, Admin, and Swagger."""

import socket
import threading
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from werkzeug.serving import make_server

from app import create_app


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="module")
def live_server(tmp_path_factory):
    db_file = tmp_path_factory.mktemp("selenium_db") / "e2e.db"
    app = create_app(db_path=str(db_file), seed=True)
    port = _find_free_port()
    server = make_server("127.0.0.1", port, app)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{port}"
    server.shutdown()


@pytest.fixture
def driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1366,900")
    try:
        browser = webdriver.Chrome(options=options)
    except Exception as exc:
        pytest.skip(f"Chrome WebDriver unavailable in this environment: {exc}")
    yield browser
    browser.quit()


def test_selenium_patient_booking_doctor_confirm_and_admin_flow(live_server, driver):
    wait = WebDriverWait(driver, 10)
    driver.get(live_server)

    # 1. Patient quick demo login & book slot
    wait.until(EC.element_to_be_clickable((By.ID, "demo-patient-btn"))).click()
    driver.find_element(By.ID, "login-submit-btn").click()

    wait.until(EC.visibility_of_element_located((By.ID, "quick-find-doctors-btn"))).click()
    book_btns = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".open-book-btn")))
    book_btns[0].click()

    available_slots = wait.until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "#modal-slots-grid .slot-chip:not(.booked)"))
    )
    available_slots[0].click()
    driver.find_element(By.ID, "booking-reason").send_keys("Selenium automated checkup")
    driver.find_element(By.ID, "confirm-booking-btn").click()

    wait.until(EC.visibility_of_element_located((By.ID, "patient-appts-table-wrap")))
    assert "Selenium automated checkup" in driver.page_source

    # 2. Logout and login as Doctor -> confirm pending appointment
    driver.find_element(By.ID, "logout-btn").click()
    wait.until(EC.element_to_be_clickable((By.ID, "demo-doctor-btn"))).click()
    driver.find_element(By.ID, "login-submit-btn").click()

    wait.until(EC.visibility_of_element_located((By.ID, "doc-manage-slots-btn")))
    confirm_btns = driver.find_elements(By.CSS_SELECTOR, ".doc-status-btn[data-status='confirmed']")
    if confirm_btns:
        confirm_btns[0].click()
        wait.until(lambda d: "marked confirmed" in d.page_source)

    # 3. Logout and login as Admin -> check KPIs
    driver.find_element(By.ID, "logout-btn").click()
    wait.until(EC.element_to_be_clickable((By.ID, "demo-admin-btn"))).click()
    driver.find_element(By.ID, "login-submit-btn").click()

    wait.until(lambda d: "Admin Overview Dashboard" in d.page_source)
    assert "Appointment Status Breakdown" in driver.page_source

    # 4. Verify Swagger UI route renders cleanly
    driver.get(f"{live_server}/apidocs/")
    wait.until(lambda d: "OpenAPI 3.0 Swagger Docs" in d.page_source)

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# Initialize the WebDriver
driver = webdriver.Chrome()

try:
    # Open the target HTML page
    driver.get(r"D:\Projects\ocean_ai\assets\checkout.html")  # Update with the correct path to the HTML file

    # Wait for the page to load
    WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "discount-code")))

    # Test Case: Apply `SAVE15` Discount Code
    discount_input = driver.find_element(By.ID, "discount-code")
    apply_button = driver.find_element(By.ID, "apply-discount")

    # Enter the discount code `SAVE15`
    discount_input.clear()
    discount_input.send_keys("SAVE15")
    apply_button.click()

    # Wait for the discount to be applied
    time.sleep(1)  # Simple wait, replace with WebDriverWait if needed

    # Verify the discount is applied
    discount_amount = driver.find_element(By.ID, "discount-amount").text
    assert discount_amount == "-$50.25", f"Expected discount amount to be -$50.25, but got {discount_amount}"

    # Test Case: Apply `WELCOME10` Discount Code
    discount_input.clear()
    discount_input.send_keys("WELCOME10")
    apply_button.click()

    # Wait for the discount to be applied
    time.sleep(1)

    # Verify the discount is applied
    discount_amount = driver.find_element(By.ID, "discount-amount").text
    assert discount_amount == "-$10.00", f"Expected discount amount to be -$10.00, but got {discount_amount}"

    # Test Case: Apply Discount Code with Subtotal Less Than $50
    # For this test, we adjust the subtotal in the JavaScript to be $50 or less
    driver.execute_script("subtotal = 40.00; updateTotal();")
    
    discount_input.clear()
    discount_input.send_keys("WELCOME10")
    apply_button.click()

    # Wait for the error message
    time.sleep(1)

    # Verify the error message
    discount_msg = driver.find_element(By.ID, "discount-message").text
    assert discount_msg == "Invalid coupon code.", f"Expected error message, but got {discount_msg}"

    # Restore subtotal for subsequent tests
    driver.execute_script("subtotal = 335.00; updateTotal();")

    # Test Case: Apply Multiple Discount Codes
    discount_input.clear()
    discount_input.send_keys("SAVE15")
    apply_button.click()

    # Wait for the discount to be applied
    time.sleep(1)

    discount_input.clear()
    discount_input.send_keys("WELCOME10")
    apply_button.click()

    # Wait for the discount to be applied
    time.sleep(1)

    # Verify only the last discount is applied
    discount_amount = driver.find_element(By.ID, "discount-amount").text
    assert discount_amount == "-$10.00", f"Expected discount amount to be -$10.00, but got {discount_amount}"

finally:
    # Close the WebDriver
    driver.quit()

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# Initialize the WebDriver
driver = webdriver.Chrome()

try:
    # Navigate to the checkout page
    driver.get(r"D:\ocean ai\assets\checkout.html")  # Update with the correct path to the HTML file

    # Test Case: Apply `SAVE15` Discount Code
    # Pre-condition: Subtotal is $335.00
    discount_input = driver.find_element(By.ID, "discount-code")
    apply_button = driver.find_element(By.ID, "apply-discount")

    # Enter the discount code `SAVE15`
    discount_input.clear()
    discount_input.send_keys("SAVE15")
    apply_button.click()

    # Wait for the discount to be applied
    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element((By.ID, "discount-message"), "Coupon applied successfully!")
    )

    # Verify the discount is 15% of $335.00
    expected_discount = 335.00 * 0.15
    discount_amount = driver.find_element(By.ID, "discount-amount").text
    assert discount_amount == f"-${expected_discount:.2f}", "SAVE15 discount not applied correctly"

    # Test Case: Apply `WELCOME10` Discount Code
    # Pre-condition: Subtotal is $335.00
    discount_input.clear()
    discount_input.send_keys("WELCOME10")
    apply_button.click()

    # Wait for the discount to be applied
    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element((By.ID, "discount-message"), "Invalid coupon code.")
    )

    # Test Case: Apply Multiple Discount Codes
    # Pre-condition: Subtotal is $335.00
    discount_input.clear()
    discount_input.send_keys("SAVE15")
    apply_button.click()

    # Wait for the discount to be applied
    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element((By.ID, "discount-message"), "Coupon applied successfully!")
    )

    # Attempt to apply `WELCOME10`
    discount_input.clear()
    discount_input.send_keys("WELCOME10")
    apply_button.click()

    # Verify that the second discount code is not applied
    discount_message = driver.find_element(By.ID, "discount-message").text
    assert discount_message == "Invalid coupon code.", "Multiple discount codes applied incorrectly"

    # Test Case: Apply `WELCOME10` Discount Code with Subtotal Less Than $50
    # Pre-condition: Subtotal is $335.00, but we will simulate a lower subtotal
    # Simulate a lower subtotal by manually setting the discount to $285.00
    driver.execute_script("document.getElementById('subtotal').textContent = '$45.00';")
    discount_input.clear()
    discount_input.send_keys("WELCOME10")
    apply_button.click()

    # Verify that the discount is not applied
    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element((By.ID, "discount-message"), "Invalid coupon code.")
    )

finally:
    # Close the WebDriver
    driver.quit()
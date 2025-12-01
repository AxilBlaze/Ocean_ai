# Product Specifications & Business Rules

## Pricing & Discounts
1. **Base Currency**: USD ($).
2. **Discount Codes**:
   - `SAVE15`: Grants a 15% discount on the subtotal.
   - `WELCOME10`: Grants a $10 flat discount (only if subtotal > $50).
   - Only one discount code can be applied at a time.
3. **Tax**: Sales tax is not calculated for this demo.

## Shipping Policies
1. **Standard Shipping**:
   - Cost: Free ($0.00).
   - Delivery Time: 5-7 business days.
2. **Express Shipping**:
   - Cost: $10.00 flat rate.
   - Delivery Time: 1-2 business days.

## Payment Processing
1. **Accepted Methods**:
   - Credit Card (Visa, Mastercard, Amex).
   - PayPal.
2. **Validation**:
   - Credit card numbers must be 16 digits (simple regex check).
   - CVV must be 3 digits.
   - Expiry date must be in the future.

## Order Limits
- Maximum order value: $5,000.00.
- Maximum quantity per item: 5 units.

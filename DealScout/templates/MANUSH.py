# 1. Create an empty list to store product names
shopping_cart = []

# 2. Accept five product names from the user and add them to the list
print("--- Add Products ---")
for i in range(5):
  product = input(f"Enter product {i + 1}: ").strip()
  shopping_cart.append(product)

# 3. Display all product names
print("\n--- Current Shopping Cart ---")
print("Products in cart:", shopping_cart)

# 4. Remove a product when a customer cancels an order
print("\n--- Cancel Order ---")
cancel_product = input(
    "Enter the product name you want to remove: "
).strip()
if cancel_product in shopping_cart:
  shopping_cart.remove(cancel_product)
  print(f"Success: '{cancel_product}' has been removed from your cart.")
else:
  print(f"Notice: '{cancel_product}' was not found in your cart.")

# 5. Search for a particular product name
print("\n--- Search Product ---")
search_product = input(
    "Enter the product name you want to search for: "
).strip()
if search_product in shopping_cart:
  print(f"Status: Yes, '{search_product}' is available in the cart.")
else:
  print(f"Status: No, '{search_product}' is not available in the cart.")

# 6. Display the total number of products after cancellation
print("\n--- Cart Summary ---")
print(f"Total number of products remaining: {len(shopping_cart)}")
print("Updated cart:", shopping_cart)
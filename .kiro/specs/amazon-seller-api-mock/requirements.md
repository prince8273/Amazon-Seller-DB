# Requirements Document

## Introduction

This document specifies the requirements for a mock Amazon Seller API (SP-API) backend. The system provides REST API endpoints that return realistic test data matching the structure and behavior of Amazon's Seller Partner API, enabling developers to test integrations without connecting to the live Amazon API.

## Glossary

- **Mock_API**: The backend system that simulates Amazon Seller API responses
- **Orders_Endpoint**: API endpoint that returns order data
- **Order_Items_Endpoint**: API endpoint that returns item details for a specific order
- **Inventory_Endpoint**: API endpoint that returns product inventory data
- **Order**: A purchase transaction containing order-level metadata
- **Order_Item**: Individual product line items within an order
- **Inventory_Record**: Product listing with stock and pricing information
- **Marketplace_Id**: Identifier for specific Amazon marketplace (e.g., US, UK, DE)
- **ASIN**: Amazon Standard Identification Number for products
- **SKU**: Stock Keeping Unit, seller's product identifier
- **FBA**: Fulfillment By Amazon
- **Currency_Code**: ISO 4217 currency code (USD, EUR, GBP, etc.)

## Requirements

### Requirement 1: Retrieve Orders

**User Story:** As a developer, I want to retrieve a list of orders, so that I can test order processing workflows.

#### Acceptance Criteria

1. WHEN the Orders_Endpoint receives a valid request, THE Mock_API SHALL return a JSON response containing up to 100 Order records
2. THE Mock_API SHALL include AmazonOrderId in each Order record
3. THE Mock_API SHALL include OrderStatus in each Order record with values from the set (Pending, Unshipped, PartiallyShipped, Shipped, Canceled, Unfulfillable)
4. THE Mock_API SHALL include PurchaseDate as an ISO 8601 timestamp in each Order record
5. THE Mock_API SHALL include LastUpdateDate as an ISO 8601 timestamp in each Order record
6. THE Mock_API SHALL include MarketplaceId in each Order record
7. THE Mock_API SHALL include OrderTotal with amount and Currency_Code in each Order record
8. THE Mock_API SHALL include NumberOfItemsShipped as a non-negative integer in each Order record
9. THE Mock_API SHALL include NumberOfItemsUnshipped as a non-negative integer in each Order record
10. THE Mock_API SHALL include PaymentMethod in each Order record
11. THE Mock_API SHALL include ShipmentServiceLevelCategory in each Order record
12. THE Mock_API SHALL include OrderType in each Order record
13. THE Mock_API SHALL include EarliestShipDate as an ISO 8601 timestamp in each Order record
14. THE Mock_API SHALL include LatestShipDate as an ISO 8601 timestamp in each Order record
15. THE Mock_API SHALL include EarliestDeliveryDate as an ISO 8601 timestamp in each Order record
16. THE Mock_API SHALL include LatestDeliveryDate as an ISO 8601 timestamp in each Order record
17. THE Mock_API SHALL include FulfillmentChannel in each Order record with values from the set (AFN, MFN) where AFN represents FBA
18. THE Mock_API SHALL include ShipServiceLevel in each Order record

### Requirement 2: Retrieve Order Items

**User Story:** As a developer, I want to retrieve line items for a specific order, so that I can test item-level processing logic.

#### Acceptance Criteria

1. WHEN the Order_Items_Endpoint receives a request with a valid AmazonOrderId, THE Mock_API SHALL return a JSON response containing all Order_Item records for that Order
2. THE Mock_API SHALL include OrderItemId in each Order_Item record
3. THE Mock_API SHALL include ASIN in each Order_Item record
4. THE Mock_API SHALL include SellerSKU in each Order_Item record
5. THE Mock_API SHALL include Title in each Order_Item record
6. THE Mock_API SHALL include QuantityOrdered as a positive integer in each Order_Item record
7. THE Mock_API SHALL include QuantityShipped as a non-negative integer in each Order_Item record
8. THE Mock_API SHALL include ItemPrice with amount and Currency_Code in each Order_Item record
9. THE Mock_API SHALL include ItemTax with amount and Currency_Code in each Order_Item record
10. THE Mock_API SHALL include ShippingPrice with amount and Currency_Code in each Order_Item record
11. THE Mock_API SHALL include ShippingTax with amount and Currency_Code in each Order_Item record
12. THE Mock_API SHALL include PromotionDiscount with amount and Currency_Code in each Order_Item record
13. THE Mock_API SHALL include PromotionDiscountTax with amount and Currency_Code in each Order_Item record
14. THE Mock_API SHALL include IsGift as a boolean in each Order_Item record
15. THE Mock_API SHALL include IsTransparency as a boolean in each Order_Item record
16. WHERE ProductInfo is available, THE Mock_API SHALL include ProductInfo in the Order_Item record
17. WHERE BuyerInfo is available, THE Mock_API SHALL include BuyerInfo in the Order_Item record
18. THE Mock_API SHALL include TaxCollection with Model and ResponsibleParty in each Order_Item record

### Requirement 3: Handle Invalid Order Item Requests

**User Story:** As a developer, I want to receive clear error messages for invalid requests, so that I can debug integration issues.

#### Acceptance Criteria

1. IF the Order_Items_Endpoint receives a request with a non-existent AmazonOrderId, THEN THE Mock_API SHALL return an HTTP 404 status code with an error message
2. IF the Order_Items_Endpoint receives a request with a malformed AmazonOrderId, THEN THE Mock_API SHALL return an HTTP 400 status code with an error message

### Requirement 4: Retrieve Inventory

**User Story:** As a developer, I want to retrieve inventory data, so that I can test inventory management workflows.

#### Acceptance Criteria

1. WHEN the Inventory_Endpoint receives a valid request, THE Mock_API SHALL return a JSON response containing Inventory_Record entries
2. THE Mock_API SHALL include SKU in each Inventory_Record
3. THE Mock_API SHALL include ASIN in each Inventory_Record
4. THE Mock_API SHALL include quantity as a non-negative integer in each Inventory_Record
5. THE Mock_API SHALL include price with amount and Currency_Code in each Inventory_Record
6. THE Mock_API SHALL include condition type in each Inventory_Record
7. THE Mock_API SHALL include MarketplaceId in each Inventory_Record
8. WHERE product attributes exist, THE Mock_API SHALL include product attributes in the Inventory_Record

### Requirement 5: Return JSON Responses

**User Story:** As a developer, I want all API responses in JSON format, so that I can parse them with standard tools.

#### Acceptance Criteria

1. THE Mock_API SHALL return all responses with Content-Type header set to application/json
2. THE Mock_API SHALL format all response bodies as valid JSON
3. FOR ALL valid JSON responses, parsing then serializing then parsing SHALL produce an equivalent data structure (round-trip property)

### Requirement 6: Support Multiple Currency Codes

**User Story:** As a developer, I want to test with different currencies, so that I can verify multi-marketplace support.

#### Acceptance Criteria

1. THE Mock_API SHALL support Currency_Code values from the set (USD, EUR, GBP, CAD, JPY, AUD)
2. WHEN returning monetary amounts, THE Mock_API SHALL include both amount and Currency_Code
3. THE Mock_API SHALL ensure Currency_Code matches the MarketplaceId for each record

### Requirement 7: Maintain Data Consistency

**User Story:** As a developer, I want consistent data across related API calls, so that I can test data integrity logic.

#### Acceptance Criteria

1. WHEN an Order is returned by the Orders_Endpoint, THE Mock_API SHALL ensure the same Order data is available for subsequent Order_Items_Endpoint requests using that AmazonOrderId
2. THE Mock_API SHALL ensure NumberOfItemsShipped plus NumberOfItemsUnshipped equals the sum of QuantityOrdered across all Order_Item records for that Order
3. THE Mock_API SHALL ensure EarliestShipDate is before or equal to LatestShipDate for each Order
4. THE Mock_API SHALL ensure EarliestDeliveryDate is before or equal to LatestDeliveryDate for each Order
5. THE Mock_API SHALL ensure PurchaseDate is before or equal to LastUpdateDate for each Order

### Requirement 8: Pagination Support

**User Story:** As a developer, I want to paginate through large result sets, so that I can test pagination logic.

#### Acceptance Criteria

1. WHEN the Orders_Endpoint returns 100 Order records, THE Mock_API SHALL include a NextToken in the response
2. WHEN the Orders_Endpoint receives a request with a valid NextToken, THE Mock_API SHALL return the next page of Order records
3. WHEN the Orders_Endpoint returns fewer than 100 Order records, THE Mock_API SHALL omit the NextToken from the response

### Requirement 9: HTTP Status Codes

**User Story:** As a developer, I want appropriate HTTP status codes, so that I can handle different response scenarios correctly.

#### Acceptance Criteria

1. WHEN a request is successful, THE Mock_API SHALL return HTTP 200 status code
2. IF a request contains invalid parameters, THEN THE Mock_API SHALL return HTTP 400 status code
3. IF a requested resource does not exist, THEN THE Mock_API SHALL return HTTP 404 status code
4. IF an internal error occurs, THEN THE Mock_API SHALL return HTTP 500 status code

### Requirement 10: Timestamp Format

**User Story:** As a developer, I want consistent timestamp formats, so that I can parse dates reliably.

#### Acceptance Criteria

1. THE Mock_API SHALL format all timestamps as ISO 8601 strings with timezone information
2. THE Mock_API SHALL ensure all timestamps represent valid dates and times

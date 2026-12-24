SEMANTIC_CONCEPTS = {

    "IDENTIFIER": [
    "id",
    "identifier",
    "uuid",
    "serial",
    "code",
    "number",
    "employee id",
    "customer id",
    "order id",
    "invoice id",
    ],

    "CURRENCY": [
        "salary",
        "income",
        "compensation",
        "payment",
        "bonus",
        "price",
        "cost",
        "expense",
        "profit",
        "revenue",
        "sales",
        "earning",
        "turnover",
        "amount",
        "fees",
        "charges",
    ],

    "CATEGORY": [
        "category",
        "subcategory",
        "segment",
        "type",
        "class",
        "group",
        "department",
        "division",
        "status",
        "mode",
    ],

    "QUANTITY": [
        "quantity",
        "qty",
        "count",
        "stock",
        "units",
        "pieces",
        "volume",
    ],

    "BOOLEAN": [
        "active",
        "inactive",
        "flag",
        "status",
        "returned",
        "verified",
        "approved",
        "enabled",
    ],

    "DATETIME": [
        "date",
        "time",
        "dob",
        "birth",
        "created",
        "updated",
        "joined",
        "invoice date",
        "order date",
        "ship date",
        "delivery",
        "availability",
    ],

    "LOCATION": [
        "location",
        "city",
        "state",
        "country",
        "district",
        "region",
        "address",
        "zipcode",
        "postal",
        "pincode",
        "place",
        "village",
    ],

    "PERSON_NAME": [
        "name",
        "customer",
        "employee",
        "manager",
        "doctor",
        "patient",
        "student",
        "owner",
    ],

    "PRODUCT_NAME": [
        "product",
        "item",
        "sku",
        "brand",
        "model",
        "article",
    ],

    "ORGANIZATION": [
        "company",
        "organization",
        "vendor",
        "supplier",
        "school",
        "college",
        "hospital",
        "university",
        "firm",
        "institute",
    ],

    "FREE_TEXT": [
        "description",
        "remarks",
        "review",
        "comment",
        "feedback",
        "notes",
    ],
}

def get_concepts(
    semantic_type: str,
) -> list[str]:
    """
    Return all concepts for a semantic type.
    """

    return SEMANTIC_CONCEPTS.get(
        semantic_type,
        [],
    )

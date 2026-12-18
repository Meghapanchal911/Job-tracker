ALLOWED_TRANSITIONS = {
    "wishlist": ["applied", "withdrawn"],
    "applied": ["screening", "rejected", "withdrawn"],
    "screening" : ["interview","rejected","withdrawn"],
    "interview":["offer","rejected","withdrawn"],
    "offer": ["withdrawn"],
    "rejected": [],
    "withdrawn" : []
    
}
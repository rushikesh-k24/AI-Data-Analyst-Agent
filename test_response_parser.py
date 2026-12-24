from src.ai.response_parser import ResponseParser

response = """
{
    "approved": "yes",
    "confidence": "high"
}
"""
result = ResponseParser.parse_validation_response(response)

print(result)

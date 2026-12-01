"""
Curio Core — Chrome Private Network Access (PNA) Middleware
Ensures Chrome Extension contexts and web pages can securely interact with localhost.
"""

class PrivateNetworkAccessMiddleware:
    """
    Injects Access-Control-Allow-Private-Network header to satisfy Chrome
    Private Network Access (PNA) requirements for localhost communication.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response["Access-Control-Allow-Private-Network"] = "true"
        return response


from django.conf import settings

class ForceInlineHTMLMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if settings.DEBUG:
            return response

        content_type = response.get('Content-Type', '')
        if 'text/html' in content_type and hasattr(response, 'content'):
            html = response.content.decode(response.charset)
            response.content = html.encode(response.charset)

        return response

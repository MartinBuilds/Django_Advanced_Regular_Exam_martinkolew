from django.views.generic import TemplateView


class HomeView(TemplateView):
    template_name = 'home.html'


class PageNotFoundView(TemplateView):
    template_name = '404.html'

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        response.status_code = 404
        return response


class ServerErrorView(TemplateView):
    template_name = '500.html'

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        response.status_code = 500
        return response


def page_not_found(request, exception):
    return PageNotFoundView.as_view()(request)


def server_error(request):
    return ServerErrorView.as_view()(request)
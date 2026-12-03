from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


class OwnerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    owner_field = 'owner'

    def test_func(self):
        owner_id = getattr(self.get_object(), f'{self.owner_field}_id')
        return owner_id == self.request.user.id
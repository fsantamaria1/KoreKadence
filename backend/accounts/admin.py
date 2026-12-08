from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm
from .models import User

# Django's built-in user forms point to its default User model,
# so these two small forms point them to ours instead.
# "Add user" form: also asks for email and names, which are required on our model.
class UserCreationForm(AdminUserCreationForm):
    class Meta(AdminUserCreationForm.Meta):
        model = User
        fields = ("username", "email", "first_name", "last_name")


# "Edit user" form.
class UserEditForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User


# Reuses Django's user admin (password handling, permissions, search).
# Its search already covers username, email and names, which the
# participant search box in the cohorts admin depends on.
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    form = UserEditForm
    add_form = UserCreationForm
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("username", "email", "first_name", "last_name", "usable_password", "password1", "password2"),
        }),
    )


    # Used by the participant search box in the cohorts admin (autocomplete_fields).
    # Hides users who are already participants, since a person can be in only one cohort. 
    # The database already blocks duplicates; this just keeps
    # them out of the list so admins don't pick someone by mistake.
    def get_search_results(self, request, queryset, search_term):
        queryset, may_have_duplicates = super().get_search_results(request, queryset, search_term)
        # The search box sends which field it's filling in; only filter for
        # Participant.user, so other user searches are unaffected.
        if (
            request.GET.get("app_label") == "cohorts"
            and request.GET.get("model_name") == "participant"
            and request.GET.get("field_name") == "user"
        ):
            queryset = queryset.filter(participant__isnull=True)
        return queryset, may_have_duplicates

from django.urls import reverse

from frontend.constants import (CATEGORY_CREATED_OR_EDITED_SUCCESSFULLY,
                                CATEGORY_DELETED_SUCCESSFULLY,
                                CATEGORY_DOES_NOT_EXIST)
from frontend.custom.decorators import is_authenticated, is_allowed
from frontend.custom.forms import TandoraForm
from frontend.custom.utils import delete_model
from frontend.custom.views import TandoraListViewMixin
from frontend.forms.categories import CategoryForm
from v1.categories.models import Category


@is_authenticated
@is_allowed('categorys')
def category_form(request):
    if request.method == 'POST':
        post_data = request.POST.copy()
        post_data['company'] = request.user.company.id
    else:
        post_data = None

    return TandoraForm(Category, CategoryForm, 'create', 'staff_v2/postlogin_form.html',
                       '/')\
        .get_form(request, success_message=CATEGORY_CREATED_OR_EDITED_SUCCESSFULLY,
                  error_message=CATEGORY_DOES_NOT_EXIST, post_data=post_data)


@is_authenticated
def edit_category(request, id):
    return TandoraForm(Category, CategoryForm, 'edit', 'staff_v2/postlogin_form.html',
                       '/')\
        .get_form(request,
                  success_message=CATEGORY_CREATED_OR_EDITED_SUCCESSFULLY,
                  error_message=CATEGORY_DOES_NOT_EXIST, id=id)


@is_authenticated
def delete_category(request, id):
    return delete_model(request, Category, id, reverse('frontend-view-categories'), '/', CATEGORY_DELETED_SUCCESSFULLY,
                        CATEGORY_DOES_NOT_EXIST)


class CategoryList(TandoraListViewMixin):
    template_name = 'staff_v2/categories/index.html'

    def get_context_data(self, *args, **kwargs):
        context = super().get_context_data(*args, **kwargs)
        context['title'] = 'Manage Categories'
        context['category_query'] = self.search_query
        return context

    @property
    def search_query(self):
        return self.request.GET.get('q', '').strip()

    def get_queryset(self):
        company_id = self.request.session['company-id']
        categories = Category.objects.filter(company_id=company_id, deleted=False)
        if self.search_query:
            categories = categories.filter(name__icontains=self.search_query)
        return categories

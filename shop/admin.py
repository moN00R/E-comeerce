from django import forms
from django.contrib import admin
from django.core.exceptions import ValidationError
from shop.models import Shop


class ShopModelForm(forms.ModelForm):
    """
    Custom form for the Admin panel to handle and validate 
    the ManyToMany categories selection.
    """
    class Meta:
        model = Shop
        fields = '__all__'

    def clean_categories(self):
        """
        Validates that all selected categories are explicitly 
        marked as shop categories.
        """
        selected_categories = self.cleaned_data.get('categories')

        if selected_categories:
            for category in selected_categories:
                if not category.related_to_shop:
                    raise ValidationError(
                        f"The category '{category.name}' cannot be assigned to a shop because it is not marked as a shop category."
                    )
        
        return selected_categories


@admin.register(Shop)
class ShopModelAdmin(admin.ModelAdmin):
    # Tell the admin panel to use your custom validation form
    form = ShopModelForm

    # Configuration for the admin dashboard list view
    list_display = ('id', 'name', 'user_profile', 'parent', 'is_active', 'is_base')
    list_filter = ('is_active', 'is_base', 'categories')
    search_fields = ('name', 'user_profile__user__username', 'description')
    
    # Improves performance when dealing with large datasets
    autocomplete_fields = ('user_profile', 'parent')
    
    # Displays the many-to-many field as a horizontal twin-box selector rather than a standard multiple-select dropdown
    filter_horizontal = ('categories',)
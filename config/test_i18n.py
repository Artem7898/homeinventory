"""Check language selection across public, private and JavaScript responses."""
from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from inventory.models import Container, Item, PublicListing
from workspaces.models import Membership, Workspace


class SiteLanguageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = get_user_model().objects.create_superuser("alex", password=None)
        cls.workspace = Workspace.objects.create(name="Family")
        Membership.objects.create(user=cls.owner, workspace=cls.workspace, role=Membership.Role.OWNER)
        cls.box = Container.objects.create(name="Kit 01", workspace=cls.workspace)
        cls.item = Item.objects.create(name="Фотоаппарат", workspace=cls.workspace, container=cls.box)

    def switch(self, language, path):
        response = self.client.post(reverse("set_language"), {"language": language, "next": path})
        self.assertRedirects(response, path, fetch_redirect_response=False)
        cookie = response.cookies[settings.LANGUAGE_COOKIE_NAME]
        self.assertEqual(cookie.value, language)
        self.assertEqual(cookie["max-age"], 365 * 24 * 60 * 60)
        return self.client.get(path)

    def test_english_default_even_for_russian_browser_or_unknown_cookie(self):
        for language in ("", "de"):
            self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = language
            page = self.client.get(reverse("login"), headers={"Accept-Language": "ru-RU,ru"})
            self.assertContains(page, '<html lang="en">')
            self.assertContains(page, 'aria-label="Interface language"')
            self.assertContains(page, 'aria-pressed="true">English</button>')
            self.assertContains(page, 'aria-pressed="false">Русский</button>')
            self.assertContains(page, "Sign in")

    def test_switch_preserves_page_query_and_user_data(self):
        self.client.force_login(self.owner)
        path = f"/search/?q=%D0%A4%D0%BE&container={self.box.pk}"
        page = self.switch("ru", path)
        self.assertContains(page, '<html lang="ru">')
        self.assertContains(page, 'aria-label="Язык интерфейса"')
        self.assertContains(page, 'aria-pressed="true">Русский</button>')
        self.assertContains(page, "Ваши вещи")
        self.assertContains(page, self.item.name)
        self.assertContains(page, "Family")
        self.assertContains(page, "Kit 01")
        self.assertContains(page, "Поиск вещей")
        self.assertContains(page, "Добавить вещь")
        self.assertContains(self.client.get(path), "Ваши вещи")
        page = self.switch("en", path)
        self.assertContains(page, "Your items")
        self.assertContains(page, self.item.name)
        self.assertNotContains(page, "Ваши вещи")

    def test_forms_errors_and_post_only_return_links(self):
        self.client.force_login(self.owner)
        path = reverse("inventory:item-create")
        page = self.switch("ru", path)
        self.assertContains(page, "Дата покупки")
        invalid = self.client.post(path, {"name": ""})
        self.assertContains(invalid, "Обязательное поле", status_code=400)
        self.assertContains(invalid, f'name="next" value="{path}"', status_code=400)
        invalid = self.client.post(reverse("inventory:label-resolve"), {"code": "abc"})
        self.assertContains(invalid, "Введите не менее 8", status_code=400)
        self.assertContains(invalid, 'name="next" value="/scanner/"', status_code=400)
        invalid = self.client.post(reverse("inventory:loan-checkout", args=[self.item.pk]), {})
        self.assertContains(invalid, f'name="next" value="{self.item.get_absolute_url()}"', status_code=400)
        self.assertContains(self.client.get("/missing/"), "Страница не найдена", status_code=404)
        self.assertContains(self.switch("en", path), "Purchase date")

    def test_labels_member_roles_and_csv(self):
        self.client.force_login(self.owner)
        page = self.switch("ru", reverse("inventory:labels"))
        self.assertContains(page, 'alt="QR-код вещи Фотоаппарат"')
        self.assertContains(page, 'alt="QR-код контейнера Kit 01"')
        self.assertRedirects(self.client.get(self.item.get_label_url()), self.item.get_absolute_url())
        members = self.client.get(reverse("workspaces:members", args=[self.workspace.pk]))
        self.assertContains(members, "Наблюдатель")
        self.assertContains(self.client.get(reverse("inventory:export-csv")), "Название,Описание")
        page = self.switch("en", self.item.get_absolute_url())
        self.assertContains(page, 'alt="QR code for item Фотоаппарат"')
        self.assertContains(self.client.get(reverse("inventory:export-csv")), "Name,Description")

    def test_public_card_keeps_supplied_title(self):
        listing = PublicListing.objects.create(
            workspace=self.workspace, item=self.item, title="Camera", description="For Leo", active=True
        )
        page = self.switch("ru", listing.get_absolute_url())
        self.assertContains(page, "Публичная карточка")
        self.assertContains(page, "<h1>Camera</h1>")
        self.assertContains(page, "For Leo")

    def test_scanner_catalog_matches_page(self):
        self.switch("ru", reverse("inventory:scanner"))
        catalog = self.client.get(reverse("javascript-catalog"))
        self.assertEqual(catalog["Content-Language"], "ru")
        self.assertIn("Cookie", catalog["Vary"])
        self.assertIn("Camera is off.", catalog.context["catalog"])
        self.assertEqual(catalog.context["catalog"]["Camera is off."], "Камера выключена.")

    def test_csrf_error_uses_selected_language(self):
        client = Client(enforce_csrf_checks=True)
        client.cookies[settings.LANGUAGE_COOKIE_NAME] = "ru"
        response = client.post(reverse("login"), {})
        self.assertContains(response, "Запрос отклонён", status_code=403)

    def test_admin_switch(self):
        self.assertContains(self.switch("ru", reverse("admin:login")), 'class="language-switch"')
        self.client.force_login(self.owner)
        for target in ("admin:index", "admin:inventory_item_changelist", "admin:inventory_item_add"):
            page = self.client.get(reverse(target))
            self.assertContains(page, 'aria-label="Язык интерфейса"', count=1)
            self.assertContains(page, 'lang="ru"')

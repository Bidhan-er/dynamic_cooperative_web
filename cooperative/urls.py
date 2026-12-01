from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("about/chairman/", views.chairman_message, name="chairman-message"),
    path("services/", views.service_list, name="service-list"),
    path("services/<slug:slug>/", views.service_detail, name="service-detail"),
    path("notices/", views.notice_list, name="notice-list"),
    path("notices/<int:pk>/", views.notice_detail, name="notice-detail"),
    path("news/", views.news_list, name="news-list"),
    path("news/<slug:slug>/", views.news_detail, name="news-detail"),
    path("gallery/", views.gallery_list, name="gallery-list"),
    path("gallery/<slug:slug>/", views.gallery_detail, name="gallery-detail"),
    path("reports/", views.report_list, name="report-list"),
    path("downloads/", views.download_list, name="download-list"),
    path("calendar/", views.calendar_page, name="calendar"),
    path("team/", views.team_list, name="team-list"),
    path("branches/", views.branch_list, name="branch-list"),
    path("contact/", views.contact, name="contact"),
    path("feedback/", views.submit_feedback, name="submit-feedback"),
    path("callback/", views.submit_callback_request, name="callback-request"),
]


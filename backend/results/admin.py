from django.contrib import admin

from .models import AssessmentComponent, AssessmentSetup, Result, ResultComponentScore


class AssessmentComponentInline(admin.TabularInline):
    model = AssessmentComponent
    extra = 0


@admin.register(AssessmentSetup)
class AssessmentSetupAdmin(admin.ModelAdmin):
    list_display = ("school_class", "subject", "teacher", "term", "academic_year")
    list_filter = ("term", "academic_year", "school_class", "subject")
    search_fields = ("teacher__name", "school_class__name", "subject__name")
    inlines = [AssessmentComponentInline]


class ResultComponentScoreInline(admin.TabularInline):
    model = ResultComponentScore
    extra = 0


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "school_class",
        "subject",
        "teacher",
        "final_total",
        "grade",
        "status",
    )
    list_filter = ("status", "term", "academic_year", "school_class", "subject")
    search_fields = ("student__student_id", "student__full_name", "teacher__name")
    inlines = [ResultComponentScoreInline]


@admin.register(AssessmentComponent)
class AssessmentComponentAdmin(admin.ModelAdmin):
    list_display = ("assessment_setup", "name", "max_mark")
    search_fields = ("name",)


@admin.register(ResultComponentScore)
class ResultComponentScoreAdmin(admin.ModelAdmin):
    list_display = ("result", "assessment_component", "score")

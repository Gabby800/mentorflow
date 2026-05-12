from django.contrib import admin

from .models import CourseModule, Quiz, QuizAttempt, QuizQuestion, StudyNote, StudyPlanItem


class QuestionInline(admin.TabularInline):
    model = QuizQuestion
    extra = 1


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    inlines = [QuestionInline]


admin.site.register(CourseModule)
admin.site.register(QuizAttempt)
admin.site.register(StudyNote)
admin.site.register(StudyPlanItem)

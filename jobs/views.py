# jobs/views.py

from django.views.generic import CreateView, ListView, DetailView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.db.models import Q
from .models import Job, Application, EmployerProfile
from .forms import ApplicationForm, JobSearchForm

class JobListView(ListView):
    model = Job
    template_name = 'jobs/job_list.html'
    paginate_by = 10

    def get_queryset(self):
        queryset = Job.objects.all().order_by('-created_at')
        keyword = self.request.GET.get('keyword')
        location = self.request.GET.get('location')
        if keyword:
            queryset = queryset.filter(Q(title__icontains=keyword) | Q(description__icontains=keyword))
        if location:
            queryset = queryset.filter(location__icontains=location)
        return queryset

class JobDetailView(DetailView):
    model = Job
    template_name = 'jobs/job_detail.html'

class JobCreateView(LoginRequiredMixin, CreateView):
    model = Job
    fields = ['title', 'description', 'location']
    template_name = 'jobs/job_form.html'

    def form_valid(self, form):
        employer = EmployerProfile.objects.get(user=self.request.user)
        form.instance.company = employer
        return super().form_valid(form)

class JobUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Job
    fields = ['title', 'description', 'location']
    template_name = 'jobs/job_form.html'

    def test_func(self):
        job = self.get_object()
        return job.company.user == self.request.user

class JobDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Job
    template_name = 'jobs/job_confirm_delete.html'
    success_url = reverse_lazy('job-list')

    def test_func(self):
        job = self.get_object()
        return job.company.user == self.request.user

class ApplyJobView(LoginRequiredMixin, CreateView):
    model = Application
    form_class = ApplicationForm
    template_name = 'jobs/apply_job.html'

    def form_valid(self, form):
        form.instance.applicant = self.request.user
        form.instance.job = Job.objects.get(pk=self.kwargs['pk'])
        response = super().form_valid(form)

        # Send confirmation email
        send_mail(
            'Application Received',
            f'You applied to {form.instance.job.title}',
            'noreply@example.com',
            [self.request.user.email],
            fail_silently=True
        )

        return response

    def get_success_url(self):
        return reverse_lazy('job-detail', kwargs={'pk': self.kwargs['pk']})

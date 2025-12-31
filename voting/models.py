from django.db import models

class Candidate(models.Model):
    name = models.CharField(max_length=100)
    party = models.CharField(max_length=100)
    symbol = models.ImageField(upload_to='symbols/')
    description = models.TextField()

    def __str__(self):
        return f"{self.name} ({self.party})"

class Vote(models.Model):
    voter_address = models.CharField(max_length=42, unique=True)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)

class Poll(models.Model):
    end_time = models.DateTimeField(help_text="Voting ends at this time (UTC)")

    def __str__(self):
        return f"Poll ends: {self.end_time}"



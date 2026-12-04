
from django.db import models


class GameHistory(models.Model):

    difficulty = models.CharField(max_length=20)

    secret_number = models.IntegerField()

    attempts = models.IntegerField()

    score = models.IntegerField()

    played_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.difficulty} - {self.score} points"

    class Meta:
        ordering = ['-played_at']

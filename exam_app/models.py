from django.db import models
from django.contrib.auth.models import User

class PassengerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    fio = models.CharField(max_length=255, verbose_name="ФИО")
    birth_date = models.DateField(verbose_name="Дата рождения")
    phone = models.CharField(max_length=20, verbose_name="Номер телефона")

    @property
    def has_review(self):
        return hasattr(self, 'review')

    def __str__(self):
        return f"{self.fio} ({self.user.username})"

class TransportCategory(models.Model):
    name = models.CharField(max_length=100, verbose_name="Вид транспорта")
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class ApplicationStatus(models.TextChoices):
    NEW = 'new', 'Новая'
    IN_PROCESS = 'in_process', 'Идет обучение'
    FINISHED = 'finished', 'Обучение завершено'

class PaymentMethod(models.TextChoices):
    CASH = 'cash', 'Наличными'
    CARD = 'card', 'Банковской картой'
    ONLINE = 'online', 'Онлайн-перевод'

class BookingRequest(models.Model):
    passenger = models.ForeignKey(PassengerProfile, on_delete=models.CASCADE, related_name='requests', verbose_name="Пассажир")
    transport = models.ForeignKey(TransportCategory, on_delete=models.CASCADE, verbose_name="Транспорт")
    start_date = models.DateField(verbose_name="Дата начала обучения")
    payment_method = models.CharField(max_length=50, choices=PaymentMethod.choices, verbose_name="Способ оплаты")
    status = models.CharField(max_length=50, choices=ApplicationStatus.choices, default=ApplicationStatus.NEW, verbose_name="Статус")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Заявка #{self.pk} - {self.transport.name} от {self.passenger.fio}"

class BookingReview(models.Model):
    booking = models.OneToOneField(BookingRequest, on_delete=models.CASCADE, related_name='review', verbose_name="Заявка")
    mark = models.CharField(max_length=10, choices=[('good', 'Отлично'), ('bad', 'Плохо')], verbose_name="Оценка")
    text = models.TextField(verbose_name="Отзыв")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Отзыв к заявке #{self.booking.pk}"

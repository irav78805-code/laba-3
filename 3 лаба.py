from enum import Enum
from dataclasses import dataclass
from datetime import time

# 1. ПЕРЕЛІЧУВАНИЙ ТИП (Enum)
class DayOfWeek(Enum):
    MONDAY = "Понеділок"
    TUESDAY = "Вівторок"
    WEDNESDAY = "Середа"
    THURSDAY = "Четвер"
    FRIDAY = "П'ятниця"

# 2. СТРУКТУРА ДАНИХ (Teacher) 
# Це дозволяє реалізувати асоціацію (звичайна стрілка на UML)
@dataclass
class Teacher:
    name: str
    department: str  # Кафедра

# 3. БАЗОВИЙ КЛАС
@dataclass
class Event:
    subject: str
    teacher: Teacher  # Тепер використовуємо об'єкт класу Teacher (Асоціація)
    room: str
    start_time: time
    end_time: time

    def __post_init__(self):
        # АРХІТЕКТУРНИЙ КРАШ-ТЕСТ: Валідація часу
        if self.start_time >= self.end_time:
            raise ValueError("Час початку не може бути пізніше або рівним часу кінця!")

    def get_info(self):
        return f"{self.subject} ({self.start_time.strftime('%H:%M')}-{self.end_time.strftime('%H:%M')}) | Викладач: {self.teacher.name}"

# 4. НАСЛІДУВАННЯ ТА ПОЛІМОРФІЗМ
class Lecture(Event):
    def get_info(self):
        return f"[Лекція] {super().get_info()} | Ауд: {self.room}"

class Practice(Event):
    def get_info(self):
        # Для практики акцентуємо увагу на кафедрі викладача
        return f"[Практика] {super().get_info()} ({self.teacher.department})"

class Exam(Event):
    def get_info(self):
        return f"!!! ЕКЗАМЕН !!! {super().get_info()} | Ауд: {self.room}"

# 5. КОНТЕКСТ-МЕНЕДЖЕР ТА КОМПОЗИЦІЯ
class Schedule:
    def __init__(self, day: DayOfWeek):
        self.day = day
        self.items = []  # Список об'єктів Event (Композиція)

    def add_event(self, event: Event):
        self.items.append(event)

    # Контекст-менеджер для перевірки накладок в аудиторії
    def check_collision(self, new_event: Event):
        class CollisionChecker:
            def __init__(self, schedule, event):
                self.schedule = schedule
                self.event = event
            
            def __enter__(self):
                for existing in self.schedule.items:
                    if existing.room == self.event.room:
                        # Спрощена логіка перевірки перетину часу
                        if not (self.event.end_time <= existing.start_time or 
                                self.event.start_time >= existing.end_time):
                            raise ValueError(f"Аудиторія {self.event.room} вже зайнята в цей час!")
                return self.schedule

            def __exit__(self, exc_type, exc_val, exc_tb):
                if exc_type is None:
                    self.schedule.add_event(self.event)
                    print(f"Система: Подію '{self.event.subject}' успішно додано.")
        
        return CollisionChecker(self, new_event)

    def display(self):
        print(f"\nРозклад на {self.day.value}:")
        if not self.items:
            print("Подій немає.")
        for item in self.items:
            # Демонстрація поліморфізму
            print(item.get_info())

# 6. ДЕМОНСТРАЦІЯ
if __name__ == "__main__":
    # Створюємо об'єкти викладачів (аналог User у Анни)
    zhukov = Teacher("Жуков С.О.", "САІТ")
    petrov = Teacher("Петров П.П.", "САІТ")

    my_schedule = Schedule(DayOfWeek.MONDAY)

    try:
        # Створюємо першу подію (Лекція)
        e1 = Lecture("Програмування", zhukov, "322", time(8, 15), time(9, 00))
        with my_schedule.check_collision(e1):
            pass

        # Створюємо другу подію (Практика)
        e2 = Practice("Системний аналіз", petrov, "322", time(10, 0), time(10, 45))
        with my_schedule.check_collision(e2):
            pass

        # Створюємо третю подію - КРАШ-ТЕСТ (накладка часу в тій же аудиторії)
        e3 = Exam("Вища математика", zhukov, "322", time(10, 30), time(12, 0))
        print("\n--- Запуск краш-тесту (накладка в ауд. 322) ---")
        with my_schedule.check_collision(e3):
            pass

    except ValueError as e:
        print(f"Результат перевірки: {e}")

    my_schedule.display()
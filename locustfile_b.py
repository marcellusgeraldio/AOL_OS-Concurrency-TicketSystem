from locust import HttpUser, task

class WebsiteUser(HttpUser):
    # Kita hapus wait_time agar serangan maksimal
    
    @task
    def attack_version_b(self):
        # Menyerang endpoint yang AMAN (sudah pakai Lock)
        self.client.post("/buy/version-b")
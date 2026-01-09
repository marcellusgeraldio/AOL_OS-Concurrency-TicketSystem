from locust import HttpUser, task

class WebsiteUser(HttpUser):
    # Kita hapus wait_time agar serangan maksimal (brutal)
    
    @task
    def attack_version_a(self):
        # Menyerang endpoint yang TIDAK AMAN
        self.client.post("/buy/version-a")
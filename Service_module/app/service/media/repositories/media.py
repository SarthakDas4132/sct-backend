from app.repositories.base import BaseRepository
from app.service.media.models.job_media import JobMedia

class JobMediaRepository(BaseRepository[JobMedia]):
    pass

job_media_repo = JobMediaRepository(JobMedia)

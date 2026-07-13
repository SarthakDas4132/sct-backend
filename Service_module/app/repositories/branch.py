from app.repositories.base import BaseRepository
from app.models.branch import Branch

class BranchRepository(BaseRepository[Branch]):
    def get_by_name(self, db, name: str) -> Branch | None:
        return db.query(self.model).filter(self.model.name == name).first()

branch_repo = BranchRepository(Branch)

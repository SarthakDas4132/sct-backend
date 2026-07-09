from app.repositories.base import BaseRepository
from app.models.customer import Customer

class CustomerRepository(BaseRepository[Customer]):
    pass

customer_repo = CustomerRepository(Customer)

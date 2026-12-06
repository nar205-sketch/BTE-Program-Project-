"""models.py - the classes for the Maintenance Request Tracker.

Three classes:
    Request  - one maintenance request (a leaky faucet, broken heater, ...)
    Tenant   - a person who lives in a unit and submits requests
    Building - holds tenants and requests, and enforces the rules
"""

from datetime import date

VALID_PRIORITIES = ("low", "medium", "high", "urgent")


class Request:
    """A single maintenance request."""

    _next_id = 1  # class-level counter so every request gets a unique ID

    def __init__(self, tenant_name, building_name, issue_type, priority,
                 description, date_opened=None):
        # --- error handling: validate the inputs ---
        priority = str(priority).lower().strip()
        if priority not in VALID_PRIORITIES:
            raise ValueError(
                f"Invalid priority '{priority}'. Choose from {VALID_PRIORITIES}."
            )
        issue_type = str(issue_type).lower().strip()
        if issue_type == "":
            raise ValueError("Issue type cannot be empty.")

        self.request_id = Request._next_id
        Request._next_id += 1

        self.tenant_name = tenant_name
        self.building_name = building_name
        self.issue_type = issue_type
        self.priority = priority
        self.description = description
        self.status = "open"  # open -> in progress -> resolved
        self.date_opened = date_opened if date_opened else date.today()
        self.date_resolved = None

    def start_work(self):
        """Mark the request as being worked on."""
        if self.status == "resolved":
            raise ValueError(f"Request {self.request_id} is already resolved.")
        self.status = "in progress"

    def resolve(self, date_resolved=None):
        """Mark the request as resolved."""
        if self.status == "resolved":
            raise ValueError(f"Request {self.request_id} is already resolved.")
        date_resolved = date_resolved if date_resolved else date.today()
        if date_resolved < self.date_opened:
            raise ValueError("Resolved date cannot be before the opened date.")
        self.status = "resolved"
        self.date_resolved = date_resolved

    def days_to_fix(self):
        """Number of days from opening to resolving (None if not resolved yet)."""
        if self.date_resolved is None:
            return None
        return (self.date_resolved - self.date_opened).days

    def to_dict(self):
        """Return the request as a dictionary (used to build the DataFrame)."""
        return {
            "request_id": self.request_id,
            "building": self.building_name,
            "tenant": self.tenant_name,
            "issue_type": self.issue_type,
            "priority": self.priority,
            "status": self.status,
            "date_opened": self.date_opened,
            "date_resolved": self.date_resolved,
            "days_to_fix": self.days_to_fix(),
        }

    def __str__(self):
        return (f"#{self.request_id} [{self.priority.upper()}] {self.issue_type} "
                f"- {self.tenant_name} ({self.status})")


class Tenant:
    """A tenant living in one unit."""

    def __init__(self, name, unit):
        self.name = name
        self.unit = unit
        self.requests = []  # LIST of this tenant's requests

    def add_request(self, request):
        self.requests.append(request)

    def open_request_count(self):
        return sum(1 for r in self.requests if r.status != "resolved")

    def __str__(self):
        return f"{self.name} (Unit {self.unit}, {len(self.requests)} requests)"


class Building:
    """A building with tenants and maintenance requests."""

    MAX_OPEN_PER_TENANT = 3  # rule: a tenant can't have more than 3 open requests

    def __init__(self, name):
        self.name = name
        self.tenants = {}         # DICTIONARY: tenant name -> Tenant
        self.requests = {}        # DICTIONARY: request ID -> Request
        self.issue_types = set()  # SET: unique issue types seen so far

    def add_tenant(self, name, unit):
        if name in self.tenants:
            raise ValueError(f"Tenant '{name}' already lives in {self.name}.")
        for tenant in self.tenants.values():
            if tenant.unit == unit:
                raise ValueError(f"Unit {unit} is already occupied.")
        self.tenants[name] = Tenant(name, unit)

    def submit_request(self, tenant_name, issue_type, priority, description,
                       date_opened=None):
        if tenant_name not in self.tenants:
            raise ValueError(f"Unknown tenant '{tenant_name}' in {self.name}.")
        tenant = self.tenants[tenant_name]
        if tenant.open_request_count() >= Building.MAX_OPEN_PER_TENANT:
            raise ValueError(
                f"{tenant_name} already has {Building.MAX_OPEN_PER_TENANT} open requests."
            )

        request = Request(tenant_name, self.name, issue_type, priority,
                          description, date_opened)
        self.requests[request.request_id] = request
        tenant.add_request(request)
        self.issue_types.add(request.issue_type)
        return request

    def get_request(self, request_id):
        if request_id not in self.requests:
            raise ValueError(f"No request with ID {request_id} in {self.name}.")
        return self.requests[request_id]

    def resolve_request(self, request_id, date_resolved=None):
        self.get_request(request_id).resolve(date_resolved)

    def open_requests(self):
        """Return open/in-progress requests, most urgent first."""
        order = {p: i for i, p in enumerate(reversed(VALID_PRIORITIES))}
        open_list = [r for r in self.requests.values() if r.status != "resolved"]
        return sorted(open_list, key=lambda r: order[r.priority])

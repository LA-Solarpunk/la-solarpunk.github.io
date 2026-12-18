"""When the site was built, for the footer: data.compiled_at."""

import zoneinfo
from datetime import datetime

from sonne.script_api import sonne_var

built = datetime.now(zoneinfo.ZoneInfo("America/Los_Angeles"))
sonne_var("compiled_at", built.strftime("%Y-%m-%d %H:%M %Z"))

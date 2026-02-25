from stamp_gen.collectors.base import BaseCollector
from stamp_gen.collectors.europeana import EuropeanaCollector
from stamp_gen.collectors.loc import LOCCollector
from stamp_gen.collectors.smithsonian import SmithsonianCollector
from stamp_gen.collectors.wikimedia import WikimediaCollector


COLLECTOR_MAP: dict[str, type[BaseCollector]] = {
    "smithsonian": SmithsonianCollector,
    "wikimedia": WikimediaCollector,
    "europeana": EuropeanaCollector,
    "loc": LOCCollector,
}


"""Base classes for AIE plugins"""

from abc import ABC, abstractmethod
from typing import Any, Generic, List, Optional, TypeVar, Union

from pydantic import BaseModel

TInput = TypeVar("TInput")
TOutput = TypeVar("TOutput")


class PluginConfig(BaseModel):
    """Base configuration for plugins"""
    enabled: bool = True


class BaseCollector(ABC, Generic[TInput, TOutput]):
    """Base class for all collectors"""

    name: str = "base_collector"
    version: str = "0.1.0"

    def __init__(self, config: Optional[PluginConfig] = None):
        self.config = config or PluginConfig()

    @abstractmethod
    async def collect(self, input_data: TInput) -> TOutput:
        """Collect data from a source"""
        pass

    async def validate_input(self, input_data: TInput) -> bool:
        """Validate input before collection"""
        return True

    async def cleanup(self) -> None:
        """Cleanup resources after collection"""
        pass


class BaseParser(ABC, Generic[TInput, TOutput]):
    """Base class for all parsers"""

    name: str = "base_parser"
    version: str = "0.1.0"

    def __init__(self, config: Optional[PluginConfig] = None):
        self.config = config or PluginConfig()

    @abstractmethod
    async def parse(self, input_data: TInput) -> TOutput:
        """Parse raw data into structured format"""
        pass


class BaseReasoner(ABC):
    """Base class for all reasoning engines"""

    name: str = "base_reasoner"
    version: str = "0.1.0"

    def __init__(self, config: Optional[PluginConfig] = None):
        self.config = config or PluginConfig()

    @abstractmethod
    async def reason(self, knowledge: Any, prompt: str) -> str:
        """Generate reasoning based on knowledge"""
        pass


class BaseExporter(ABC, Generic[TInput]):
    """Base class for all exporters"""

    name: str = "base_exporter"
    version: str = "0.1.0"
    supported_formats: List[str] = []

    def __init__(self, config: Optional[PluginConfig] = None):
        self.config = config or PluginConfig()

    @abstractmethod
    async def export(self, data: TInput, format: Optional[str] = None) -> Union[bytes, str]:
        """Export data to specified format"""
        pass

    def supports_format(self, format: str) -> bool:
        """Check if exporter supports a format"""
        return format.lower() in self.supported_formats

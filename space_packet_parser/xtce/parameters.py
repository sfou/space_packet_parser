"""ParameterType definitions"""

from dataclasses import dataclass

import lxml.etree as ElementTree
from lxml.builder import ElementMaker

import space_packet_parser as spp
from space_packet_parser import common
from space_packet_parser.xtce import parameter_types


@dataclass
class Parameter(common.Parseable, common.XmlObject):
    """<xtce:Parameter>

    Parameters
    ----------
    name : str
        Parameter name. Typically something like MSN__PARAMNAME
    parameter_type : parameter_types.ParameterType
        Parameter type object that describes how the parameter is stored.
    short_description : str
        Short description of parameter as parsed from XTCE
    long_description : str
        Long description of parameter as parsed from XTCE
    """

    name: str
    parameter_type: parameter_types.ParameterType
    short_description: str | None = None
    long_description: str | None = None

    def parse(self, packet: spp.SpacePacket) -> None:
        """Parse this parameter from the packet data.

        Parse the parameter and add it to the packet dictionary.
        """
        parsed_value = self.parameter_type.parse_value(packet)
        packet[self.name] = parsed_value

        if isinstance(parsed_value, common.AggregateParameter):
            self._add_aggregate_members_to_packet(packet=packet, aggregate_name=self.name, aggregate_value=parsed_value)

    @staticmethod
    def _add_aggregate_members_to_packet(
        packet: spp.SpacePacket, *, aggregate_name: str, aggregate_value: common.AggregateParameter
    ) -> None:
        """Add aggregate members to the packet under XTCE dot syntax names."""
        for member_name, member_value in aggregate_value.items():
            member_key = f"{aggregate_name}.{member_name}"
            if member_key in packet:
                raise ValueError(f"Aggregate member name collision for key {member_key}.")
            packet[member_key] = member_value

            if isinstance(member_value, common.AggregateParameter):
                Parameter._add_aggregate_members_to_packet(
                    packet=packet, aggregate_name=member_key, aggregate_value=member_value
                )

    @classmethod
    def from_xml(
        cls,
        element: ElementTree.Element,
        *,
        parameter_type_lookup: dict[str, parameter_types.ParameterType],
        tree: ElementTree.ElementTree | None = None,
        parameter_lookup: dict[str, any] | None = None,
        container_lookup: dict[str, any] | None = None,
    ) -> "Parameter":
        """Create a Parameter object from an XML element.

        Parameters
        ----------
        element : ElementTree.Element
            XML element
        tree: Optional[ElementTree.Element]
            Ignored
        parameter_lookup: Optional[dict]
            Ignored
        parameter_type_lookup: dict[str, ParameterType]
            Ignored
        container_lookup: Optional[dict[str, SequenceContainer]]
            Ignored

        Returns
        -------
        : Parameter
        """
        parameter_name = element.attrib["name"]

        parameter_type_name = element.attrib["parameterTypeRef"]

        # Lookup from within the parameter type cache
        parameter_type_object = parameter_type_lookup[parameter_type_name]

        parameter_short_description = (
            element.attrib["shortDescription"] if ("shortDescription" in element.attrib) else None
        )
        parameter_long_description = (
            element.find("LongDescription").text if (element.find("LongDescription") is not None) else None
        )

        return cls(
            name=parameter_name,
            parameter_type=parameter_type_object,
            short_description=parameter_short_description,
            long_description=parameter_long_description,
        )

    def to_xml(self, *, elmaker: ElementMaker) -> ElementTree.Element:
        """Create a Parameter XML element

        Parameters
        ----------
        elmaker : ElementMaker
            Element factory with predefined namespace

        Returns
        -------
        : ElementTree.Element
        """
        parameter_attrib = {
            "name": self.name,
            "parameterTypeRef": self.parameter_type.name,
        }
        if self.short_description:
            parameter_attrib["shortDescription"] = self.short_description

        element = elmaker.Parameter(**parameter_attrib)

        if self.long_description:
            element.append(elmaker.LongDescription(self.long_description))

        return element

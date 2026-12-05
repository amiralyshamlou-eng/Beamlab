
import pytest

from models.beam import Beam
from models.supports import Support
from models.loads import PointLoad, DistributedLoad, PointMoment
from analysis.reactions import identify_beam_configuration, calculate_reactions


# --------------------------------------------------
# Beam configuration tests
# --------------------------------------------------

def test_simply_supported_pin_left():
    beam = Beam(6)
    beam.supports.append(Support(0, "Pin", "A"))
    beam.supports.append(Support(6, "Roller", "B"))

    result = identify_beam_configuration(beam)

    assert result == "SIMPLY_SUPPORTED_PIN_LEFT"


def test_simply_supported_pin_right():
    beam = Beam(6)
    beam.supports.append(Support(0, "Roller", "A"))
    beam.supports.append(Support(6, "Pin", "B"))

    result = identify_beam_configuration(beam)

    assert result == "SIMPLY_SUPPORTED_PIN_RIGHT"


def test_cantilever_fixed_left():
    beam = Beam(6)
    beam.supports.append(Support(0, "Fixed", "A"))

    result = identify_beam_configuration(beam)

    assert result == "CANTILEVER_FIXED_LEFT"


def test_cantilever_fixed_right():
    beam = Beam(6)
    beam.supports.append(Support(6, "Fixed", "B"))

    result = identify_beam_configuration(beam)

    assert result == "CANTILEVER_FIXED_RIGHT"


def test_invalid_support_configuration():
    beam = Beam(6)
    beam.supports.append(Support(0, "Pin", "A"))
    beam.supports.append(Support(6, "Pin", "B"))

    with pytest.raises(ValueError):
        identify_beam_configuration(beam)


def test_support_type_is_case_insensitive():
    beam = Beam(6)
    beam.supports.append(Support(0, "PIN", "A"))
    beam.supports.append(Support(6, "rOlLeR", "B"))

    result = identify_beam_configuration(beam)

    assert result == "SIMPLY_SUPPORTED_PIN_LEFT"


def test_support_position_within_tolerance():
    beam = Beam(6)
    beam.supports.append(Support(0.0005, "Pin", "A"))
    beam.supports.append(Support(6, "Roller", "B"))

    result = identify_beam_configuration(beam)

    assert result == "SIMPLY_SUPPORTED_PIN_LEFT"


def test_two_supports_at_same_end():
    beam = Beam(6)
    beam.supports.append(Support(0, "Pin", "A"))
    beam.supports.append(Support(0, "Roller", "B"))

    with pytest.raises(ValueError):
        identify_beam_configuration(beam)


def test_support_at_middle_of_beam():
    beam = Beam(6)
    beam.supports.append(Support(3, "Fixed", "A"))

    with pytest.raises(ValueError):
        identify_beam_configuration(beam)


# --------------------------------------------------
# Reaction calculation tests
# --------------------------------------------------

def test_simply_supported_point_load():
    beam = Beam(6)
    beam.supports.append(Support(0, "Pin", "A"))
    beam.supports.append(Support(6, "Roller", "B"))
    beam.loads.append(PointLoad("P1", -10, 2))

    results = calculate_reactions(beam)

    assert results.reactions[0].vertical_force == pytest.approx(
        6.667, abs=0.001
    )
    assert results.reactions[1].vertical_force == pytest.approx(
        3.333, abs=0.001
    )


def test_simply_supported_distributed_load():
    beam = Beam(6)
    beam.supports.append(Support(0, "Pin", "A"))
    beam.supports.append(Support(6, "Roller", "B"))
    beam.loads.append(DistributedLoad("D1", -5, 2, 4))

    results = calculate_reactions(beam)

    assert results.reactions[0].vertical_force == pytest.approx(5)
    assert results.reactions[1].vertical_force == pytest.approx(5)


def test_simply_supported_point_moment():
    beam = Beam(6)
    beam.supports.append(Support(0, "Pin", "A"))
    beam.supports.append(Support(6, "Roller", "B"))
    beam.loads.append(PointMoment("M1", 12, 3))

    results = calculate_reactions(beam)

    assert results.reactions[0].vertical_force == pytest.approx(2)
    assert results.reactions[1].vertical_force == pytest.approx(-2)


def test_cantilever_fixed_left_point_load():
    beam = Beam(4)
    beam.supports.append(Support(0, "Fixed", "A"))
    beam.loads.append(PointLoad("P1", -10, 3))

    results = calculate_reactions(beam)

    assert results.reactions[0].vertical_force == pytest.approx(10)
    assert results.reactions[0].moment == pytest.approx(30)


def test_cantilever_fixed_right_point_load():
    beam = Beam(4)
    beam.supports.append(Support(4, "Fixed", "B"))
    beam.loads.append(PointLoad("P1", -10, 1))

    results = calculate_reactions(beam)

    assert results.reactions[0].vertical_force == pytest.approx(10)
    assert results.reactions[0].moment == pytest.approx(-30)


def test_cantilever_fixed_left_distributed_load():
    beam = Beam(4)
    beam.supports.append(Support(0, "Fixed", "A"))
    beam.loads.append(DistributedLoad("D1", -5, 1, 3))

    results = calculate_reactions(beam)

    assert results.reactions[0].vertical_force == pytest.approx(10)
    assert results.reactions[0].moment == pytest.approx(20)


def test_cantilever_fixed_right_point_moment():
    beam = Beam(4)
    beam.supports.append(Support(4, "Fixed", "B"))
    beam.loads.append(PointMoment("M1", 12, 2))

    results = calculate_reactions(beam)

    assert results.reactions[0].vertical_force == pytest.approx(0)
    assert results.reactions[0].moment == pytest.approx(-12)


def test_simply_supported_combined_loads():
    beam = Beam(6)
    beam.supports.append(Support(0, "Pin", "A"))
    beam.supports.append(Support(6, "Roller", "B"))

    beam.loads.append(PointLoad("P1", -10, 2))
    beam.loads.append(DistributedLoad("D1", -5, 2, 4))
    beam.loads.append(PointMoment("M1", 12, 3))

    results = calculate_reactions(beam)

    assert results.reactions[0].vertical_force == pytest.approx(
        13.667, abs=0.001
    )
    assert results.reactions[1].vertical_force == pytest.approx(
        6.333, abs=0.001
    )


# --------------------------------------------------
# Static equilibrium helper
# --------------------------------------------------

def assert_static_equilibrium(beam, results):

    total_force = 0
    total_moment_left = 0
    total_moment_right = 0

    for load in beam.loads:

        if isinstance(load, PointLoad):
            total_force += load.magnitude
            total_moment_left += load.magnitude * load.position
            total_moment_right += (
                load.magnitude * (load.position - beam.length)
            )

        elif isinstance(load, DistributedLoad):
            load_length = abs(
                load.start_position - load.end_position
            )

            resultant = load.intensity * load_length

            centroid = (
                load.start_position + load.end_position
            ) / 2

            total_force += resultant
            total_moment_left += resultant * centroid
            total_moment_right += (
                resultant * (centroid - beam.length)
            )

        elif isinstance(load, PointMoment):
            total_moment_left += load.magnitude
            total_moment_right += load.magnitude

    for reaction in results.reactions:

        total_force += reaction.vertical_force

        total_moment_left += (
            reaction.vertical_force * reaction.support.position
            + reaction.moment
        )

        total_moment_right += (
            reaction.vertical_force
            * (reaction.support.position - beam.length)
            + reaction.moment
        )

    assert total_force == pytest.approx(0, abs=0.001)
    assert total_moment_left == pytest.approx(0, abs=0.001)
    assert total_moment_right == pytest.approx(0, abs=0.001)


# --------------------------------------------------
# Static equilibrium tests
# --------------------------------------------------

def test_static_equilibrium_simply_supported_pin_left():

    beam = Beam(6)
    beam.supports.append(Support(0, "Pin", "A"))
    beam.supports.append(Support(6, "Roller", "B"))

    beam.loads.append(PointLoad("P1", -10, 2))
    beam.loads.append(DistributedLoad("D1", -5, 2, 4))
    beam.loads.append(PointMoment("M1", 12, 3))

    results = calculate_reactions(beam)

    assert_static_equilibrium(beam, results)


def test_static_equilibrium_cantilever_fixed_left():

    beam = Beam(4)
    beam.supports.append(Support(0, "Fixed", "A"))

    beam.loads.append(PointLoad("P1", -10, 3))
    beam.loads.append(DistributedLoad("D1", -5, 1, 3))
    beam.loads.append(PointMoment("M1", 12, 2))

    results = calculate_reactions(beam)

    assert_static_equilibrium(beam, results)


def test_static_equilibrium_cantilever_fixed_right():

    beam = Beam(4)
    beam.supports.append(Support(4, "Fixed", "B"))

    beam.loads.append(PointLoad("P1", -10, 1))
    beam.loads.append(DistributedLoad("D1", -5, 1, 3))
    beam.loads.append(PointMoment("M1", 12, 2))

    results = calculate_reactions(beam)

    assert_static_equilibrium(beam, results)


def test_static_equilibrium_simply_supported_pin_right():

    beam = Beam(6)
    beam.supports.append(Support(0, "Roller", "A"))
    beam.supports.append(Support(6, "Pin", "B"))

    beam.loads.append(PointLoad("P1", -10, 2))
    beam.loads.append(DistributedLoad("D1", -5, 2, 4))
    beam.loads.append(PointMoment("M1", 12, 3))

    results = calculate_reactions(beam)

    assert_static_equilibrium(beam, results)

def test_reactions_with_support_position_within_tolerance():

    beam = Beam(6)

    left_support = Support(0.0005, "Pin", "A")
    right_support = Support(6, "Roller", "B")

    beam.supports.extend([left_support, right_support])

    beam.loads.append(PointLoad("P1", -10, 2))

    results = calculate_reactions(beam)

    assert results.reactions[0].vertical_force == pytest.approx(
        6.6666667
    )

    assert results.reactions[1].vertical_force == pytest.approx(
        3.3333333
    )

    # Original model position must remain unchanged.
    assert left_support.position == 0.0005


from models.results import AnalysisResults, Reaction
from models.loads import PointLoad, DistributedLoad, PointMoment


POSITION_ABS_TOLERANCE = 0.001
POSITION_REL_TOLERANCE = 1e-6


def _is_at_position(actual, expected):
    tolerance = (
        POSITION_ABS_TOLERANCE
        + POSITION_REL_TOLERANCE * abs(expected)
    )
    return abs(actual - expected) <= tolerance


def identify_beam_configuration(beam):

    length = beam.length
    supports = beam.supports

    if length <= 0:
        raise ValueError("Beam length must be positive.")

    if len(supports) == 2:

        left_supports = [
            s for s in supports
            if _is_at_position(s.position, 0)
        ]

        right_supports = [
            s for s in supports
            if _is_at_position(s.position, length)
        ]

        if len(left_supports) != 1 or len(right_supports) != 1:
            raise ValueError(
                "Two supports must be located at opposite beam ends."
            )

        left_type = left_supports[0].support_type.strip().lower()
        right_type = right_supports[0].support_type.strip().lower()

        if left_type == "pin" and right_type == "roller":
            return "SIMPLY_SUPPORTED_PIN_LEFT"

        elif left_type == "roller" and right_type == "pin":
            return "SIMPLY_SUPPORTED_PIN_RIGHT"

        else:
            raise ValueError("Unsupported support configuration.")

    elif len(supports) == 1:

        support = supports[0]
        support_type = support.support_type.strip().lower()

        if support_type != "fixed":
            raise ValueError("A single support must be Fixed.")

        if _is_at_position(support.position, 0):
            return "CANTILEVER_FIXED_LEFT"

        elif _is_at_position(support.position, length):
            return "CANTILEVER_FIXED_RIGHT"

        else:
            raise ValueError(
                "Fixed support must be located at a beam end."
            )

    else:
        raise ValueError(
            "Beam must have either one or two supports."
        )


def _calculate_load_resultants(beam):

    total_vertical_force = 0
    total_moment_about_left = 0

    for load in beam.loads:

        if isinstance(load, PointLoad):

            total_vertical_force += load.magnitude

            total_moment_about_left += (
                load.magnitude * load.position
            )

        elif isinstance(load, DistributedLoad):

            length_of_load = abs(load.start_position - load.end_position)

            resultant = load.intensity * length_of_load

            centroid = (load.start_position + load.end_position) / 2

            total_vertical_force += resultant

            total_moment_about_left += (resultant * centroid)

        elif isinstance(load, PointMoment):

            total_moment_about_left += load.magnitude

        else:
            raise TypeError("Unsupported load type.")

    return total_vertical_force, total_moment_about_left


def calculate_reactions(beam):

    configuration = identify_beam_configuration(beam)

    total_force, total_moment_left = (
        _calculate_load_resultants(beam)
    )

    results = AnalysisResults()

    if configuration in (
            "SIMPLY_SUPPORTED_PIN_LEFT",
            "SIMPLY_SUPPORTED_PIN_RIGHT"):

        left_support = next(
            s for s in beam.supports
            if _is_at_position(s.position, 0)
        )

        right_support = next(
            s for s in beam.supports
            if _is_at_position(s.position, beam.length)
        )
        left_position = 0
        right_position = beam.length


        right_reaction = -total_moment_left / (right_position - left_position)
        left_reaction = -total_force - right_reaction

        print(type(left_support), type(right_support))
        print(left_support, right_support)
        results.reactions.append(
            Reaction(
                left_support,
                0,
                left_reaction,
                0
            )
        )

        results.reactions.append(
            Reaction(
                right_support,
                0,
                right_reaction,
                0
            )
        )


    elif configuration == "CANTILEVER_FIXED_LEFT":

        support = beam.supports[0]

        vertical_reaction = -total_force
        reaction_moment = -total_moment_left

        results.reactions.append(
            Reaction(
                support,
                0,
                vertical_reaction,
                reaction_moment
            )
        )

    elif configuration == "CANTILEVER_FIXED_RIGHT":

        support = beam.supports[0]

        vertical_reaction = -total_force

        total_moment_about_right = (
            total_moment_left - beam.length * total_force
        )

        reaction_moment = -total_moment_about_right

        results.reactions.append(
            Reaction(
                support,
                0,
                vertical_reaction,
                reaction_moment
            )
        )

    return results

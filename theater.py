# New Year's Eve Movie Marathon
# Write your program in this file. It's the one you turn in.
# Work in order: Level 1 first, then 2, 3, 4, 5. Run "python check.py" any time.
#
# My plan:
#

from data import CHART, EVENTS, SHOWS


# -------- Level 1 --------
# Every open seat, as a list of (row, seat).

def open_seats(chart):
    seats = []

    for row_index, row in enumerate(chart):
        for seat_index, seat in enumerate(row):
            if seat == "O":
                seats.append((row_index + 1, seat_index + 1))

    return seats



# -------- Level 2 --------
# Every way to seat `size` people side by side in one row.
# Each way is a list of (row, seat).

def all_spots(chart, size):
    spots = []

    for row_index, row in enumerate(chart):
        for seat_index in range(len(row) - size + 1):
            group = row[seat_index:seat_index + size]

            if group == "O" * size:
                spot = []

                for i in range(size):
                    spot.append((row_index + 1, seat_index + i + 1))

                spots.append(spot)

    return spots




# -------- Level 3 --------
# The (row, seat) of the leftmost seat of the best spot, or None.
# The README has the space rule, the distance rule and the tie rules.
def best_spot(chart, size):
    best = None
    best_score = None

    middle_row = (len(chart) + 1) / 2

    for row_index, row in enumerate(chart):
        middle_seat = (len(row) + 1) / 2

        for seat_index in range(len(row) - size + 1):
            group = row[seat_index:seat_index + size]

            if group != "O" * size:
                continue

            if seat_index > 0 and row[seat_index - 1] != "O":
                continue

            if seat_index + size < len(row):
                if row[seat_index + size] != "O":
                    continue

            group_middle = seat_index + 1 + (size - 1) / 2

            distance = (
                abs(row_index + 1 - middle_row)
                + abs(group_middle - middle_seat)
            )

            score = (distance, -(row_index + 1), seat_index + 1)

            if best_score is None or score < best_score:
                best_score = score
                best = (row_index + 1, seat_index + 1)

    return best


# -------- Level 4 --------
# Run a night of bookings and cancellations.
# Returns (final_chart, seated, waitlist).
def run_night(chart, events):
    final_chart = list(chart)
    seated = {}
    waitlist = []

    group_sizes = {}

    for event in events:
        action = event[0]
        name = event[1]

        if action == "book":
            size = event[2]

            spot = best_spot(final_chart, size)

            if spot is None:
                waitlist.append((name, size))
            else:
                row, seat = spot

                row_index = row - 1
                seat_index = seat - 1

                final_chart[row_index] = (
                    final_chart[row_index][:seat_index]
                    + "X" * size
                    + final_chart[row_index][seat_index + size:]
                )

                seated[name] = spot
                group_sizes[name] = size

        elif action == "cancel":

            if name in seated:
                row, seat = seated[name]
                size = group_sizes[name]

                row_index = row - 1
                seat_index = seat - 1

                final_chart[row_index] = (
                    final_chart[row_index][:seat_index]
                    + "O" * size
                    + final_chart[row_index][seat_index + size:]
                )

                del seated[name]
                del group_sizes[name]

            else:
                waitlist = [
                    group for group in waitlist
                    if group[0] != name
                ]

            # Try to seat everyone on the waitlist.
            remaining = []

            for waiting_name, waiting_size in waitlist:
                spot = best_spot(final_chart, waiting_size)

                if spot is None:
                    remaining.append((waiting_name, waiting_size))
                else:
                    row, seat = spot

                    row_index = row - 1
                    seat_index = seat - 1

                    final_chart[row_index] = (
                        final_chart[row_index][:seat_index]
                        + "X" * waiting_size
                        + final_chart[row_index][seat_index + waiting_size:]
                    )

                    seated[waiting_name] = spot
                    group_sizes[waiting_name] = waiting_size

            waitlist = remaining

    return final_chart, seated, [name for name, size in waitlist]


# -------- Level 5 --------
# One spot per show for a group that stays all night, with the fewest moves.
def marathon_plan(shows, size):
    if not shows:
        return []

    options = []

    for time, chart in shows:
        spots = all_spots(chart, size)

        valid_spots = []

        for spot in spots:
            row, seat = spot[0]

            # Check the space rule.
            theater_row = chart[row - 1]

            left_ok = (
                seat == 1 or theater_row[seat - 2] == "O"
            )

            right_ok = (
                seat + size - 1 == len(theater_row)
                or theater_row[seat + size - 1] == "O"
            )

            if left_ok and right_ok:
                valid_spots.append((row, seat))

        if not valid_spots:
            return None

        options.append(valid_spots)

    def distance(spot, chart):
        row, seat = spot

        middle_row = (len(chart) + 1) / 2
        middle_seat = (len(chart[row - 1]) + 1) / 2

        group_middle = seat + (size - 1) / 2

        return (
            abs(row - middle_row)
            + abs(group_middle - middle_seat)
        )

    # Each spot stores (moves, total_distance, plan).
    previous = {}

    first_chart = shows[0][1]

    for spot in options[0]:
        previous[spot] = (
            0,
            distance(spot, first_chart),
            [spot]
        )

    for index in range(1, len(shows)):
        current = {}
        chart = shows[index][1]

        for spot in options[index]:
            best_plan = None

            for old_spot, old_result in previous.items():
                moves, total_distance, plan = old_result

                new_moves = moves + (old_spot != spot)

                new_distance = (
                    total_distance + distance(spot, chart)
                )

                candidate = (
                    new_moves,
                    new_distance,
                    plan + [spot]
                )

                if best_plan is None or candidate[:2] < best_plan[:2]:
                    best_plan = candidate

            current[spot] = best_plan

        previous = current

    best = min(previous.values(), key=lambda result: result[:2])

    return best[2]


if __name__ == "__main__":
    # Try your functions here.
    print(open_seats(CHART))


def open_seats(chart):
    seats = []

    for row_index, row in enumerate(chart):
        for seat_index, seat in enumerate(row):
            if seat == "O":
                seats.append((row_index + 1, seat_index + 1))

    return seats


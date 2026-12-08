"""Complete the two Lab 12 TODOs. Keep inputs unchanged."""


def floyd_warshall(weights):
    """Return all-pairs distances, or None if a negative cycle exists."""
    n = len(weights)

    # Step 1: copy each row so the input matrix is not changed
    distance = [row[:] for row in weights]

    # Step 2: k is the outer loop. Round k allows vertex k as an intermediate stop
    for k in range(n):
        for i in range(n):
            for j in range(n):
                candidate = distance[i][k] + distance[k][j]
                if candidate < distance[i][j]:
                    distance[i][j] = candidate

    # Step 3: a negative diagonal entry means a negative cycle exists
    for v in range(n):
        if distance[v][v] < 0:
            return None

    return distance


def edit_distance(a, b):
    """Return the minimum number of insertions, deletions, and substitutions."""
    m = len(a)
    n = len(b)

    # Step 1: build an (m+1) by (n+1) table of zeros
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    # Step 2: base cases. i deletions down column 0, j insertions across row 0
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j

    # Step 3: fill the rest of the table row by row
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                cost = 0
            else:
                cost = 1
            dp[i][j] = min(dp[i - 1][j] + 1,          # delete a[i-1]
                           dp[i][j - 1] + 1,          # insert b[j-1]
                           dp[i - 1][j - 1] + cost)   # substitute or match

    return dp[m][n]


if __name__ == "__main__":
    from lab_checks import check_dp

    raise SystemExit(check_dp(floyd_warshall, edit_distance))
"""
GraphQL queries for MTBL data.
"""

# Player valuations query
GET_PLAYER_VALUATIONS = """
query GetPlayerValuations($limit: Int!, $seasonId: Int32) {
    players(limit: $limit) {
        name
        primaryPosition
        proTeam
        playerValuations(where: {seasonId: {_eq: $seasonId}}) {
            totalDollars
            totalZ
            tier
            seasonId
            primaryPosition
        }
    }
}
"""

# Player stats (batting) query
GET_PLAYER_BATTING_STATS = """
query GetPlayerBattingStats($limit: Int!, $seasonId: Int32, $statPeriod: String) {
    players(limit: $limit) {
        name
        primaryPosition
        proTeam
        playerStatsBattings(
            where: {
                seasonId: {_eq: $seasonId}
                statPeriod: {_eq: $statPeriod}
            }
        ) {
            hr
            rbi
            avg
            obp
            slg
            sb
            r
            h
            ab
            bb
            so
            statPeriod
            seasonId
        }
    }
}
"""

# Player stats (pitching) query
GET_PLAYER_PITCHING_STATS = """
query GetPlayerPitchingStats($limit: Int!, $seasonId: Int32, $statPeriod: String) {
    players(limit: $limit) {
        name
        primaryPosition
        proTeam
        playerStatsPitchings(
            where: {
                seasonId: {_eq: $seasonId}
                statPeriod: {_eq: $statPeriod}
            }
        ) {
            era
            whip
            k
            w
            sv
            ip
            h
            bb
            er
            gp
            gs
            statPeriod
            seasonId
        }
    }
}
"""

package br.ascension.core;

/** Keep Packet Fixer's grace period for an outstanding challenge and its login timeout. */
public final class Heartbeat {
    private Heartbeat() {}

    public static long interval(long configured, boolean awaitingReply) {
        return awaitingReply ? configured : Math.min(configured, 15_000L);
    }
}

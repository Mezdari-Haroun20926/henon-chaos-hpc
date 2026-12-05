import argparse
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter, FFMpegWriter


def compute_background(a, b, n_burn=2000, n_pts=25000):
    x, y = 0.1, 0.1
    for _ in range(n_burn):
        x, y = 1.0 - a * x * x + y, b * x
        if abs(x) > 10.0 or abs(y) > 10.0:
            return np.array([]), np.array([])
    xs = np.empty(n_pts)
    ys = np.empty(n_pts)
    count = 0
    for _ in range(n_pts):
        x, y = 1.0 - a * x * x + y, b * x
        if abs(x) > 10.0 or abs(y) > 10.0:
            break
        xs[count] = x
        ys[count] = y
        count += 1
    return xs[:count], ys[:count]


def compute_trajectories(a, b, x0, y0, eps, n_steps, burn=0, x2_init=None, y2_init=None):
    cx1, cy1 = x0, y0
    for _ in range(burn):
        cx1, cy1 = 1.0 - a * cx1 * cx1 + cy1, b * cx1
        if abs(cx1) > 10.0 or abs(cy1) > 10.0:
            return np.array([]), np.array([]), np.array([]), np.array([]), np.array([])

    if x2_init is not None and y2_init is not None:
        cx2, cy2 = x2_init, y2_init
    else:
        cx2, cy2 = cx1 + eps, cy1

    x1, y1 = [cx1], [cy1]
    x2, y2 = [cx2], [cy2]
    deltas = [np.hypot(cx1 - cx2, cy1 - cy2)]

    for _ in range(n_steps):
        nx1, ny1 = 1.0 - a * cx1 * cx1 + cy1, b * cx1
        nx2, ny2 = 1.0 - a * cx2 * cx2 + cy2, b * cx2
        if max(abs(nx1), abs(ny1), abs(nx2), abs(ny2)) > 10.0:
            break
        cx1, cy1, cx2, cy2 = nx1, ny1, nx2, ny2
        x1.append(cx1)
        y1.append(cy1)
        x2.append(cx2)
        y2.append(cy2)
        deltas.append(np.hypot(cx1 - cx2, cy1 - cy2))

    return (
        np.array(x1), np.array(y1),
        np.array(x2), np.array(y2),
        np.array(deltas),
    )


def main():
    parser = argparse.ArgumentParser(description="Animation discrete de deux trajectoires de Henon")
    parser.add_argument("--a", type=float, default=None, help="Parametre a (ex: 1.4, 1.3, 1.0)")
    parser.add_argument("--b", type=float, default=0.3, help="Parametre b (defaut: 0.3)")
    parser.add_argument("--eps", type=float, default=1e-12, help="Ecart initial epsilon (defaut: 1e-12)")
    parser.add_argument("--burn", type=int, default=0, help="Iterations de burn-in pour la trajectoire 1 (defaut: 0)")
    parser.add_argument("--x2", type=float, default=None, help="Coordonnee x initiale de la trajectoire 2")
    parser.add_argument("--y2", type=float, default=None, help="Coordonnee y initiale de la trajectoire 2")
    parser.add_argument("--steps", type=int, default=100, help="Nombre d'iterations animees (defaut: 100)")
    parser.add_argument("--trail", type=int, default=5, help="Longueur de la trainee (defaut: 5)")
    parser.add_argument("--fps", type=int, default=8, help="Images par seconde (defaut: 8)")
    parser.add_argument("--out", type=str, default=None, help="Chemin de sortie (.gif ou .mp4)")
    args = parser.parse_args()

    if args.a is None:
        raw = input("Valeur du parametre a (defaut 1.4) : ").strip()
        a = float(raw) if raw else 1.4
    else:
        a = args.a

    b = args.b
    x0, y0 = 0.1, 0.1
    out_path = args.out or f"assets/henon_anim_a{a:g}.gif"
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)

    bg_x, bg_y = compute_background(a, b)
    x1, y1, x2, y2, deltas = compute_trajectories(
        a, b, x0, y0, args.eps, args.steps,
        burn=args.burn, x2_init=args.x2, y2_init=args.y2,
    )
    n_frames = len(x1)
    if n_frames < 2:
        print(f"[!] Divergence immediate vers l'infini pour a={a}, b={b}.")
        return

    deltas_safe = np.clip(deltas, 1e-16, None)

    fig, (ax_phase, ax_delta) = plt.subplots(
        1, 2, figsize=(13, 5.8), gridspec_kw={"width_ratios": [1.35, 1.0]}
    )
    fig.patch.set_facecolor("#0d0d0d")

    # --- Panneau gauche : Espace des phases ---
    ax_phase.set_facecolor("#0d0d0d")
    if len(bg_x) > 0:
        ax_phase.scatter(bg_x, bg_y, s=0.5, color="#888888", alpha=0.22, linewidths=0, zorder=1)

    all_x = np.concatenate([bg_x, x1, x2]) if len(bg_x) > 0 else np.concatenate([x1, x2])
    all_y = np.concatenate([bg_y, y1, y2]) if len(bg_y) > 0 else np.concatenate([y1, y2])
    xmin, xmax = np.min(all_x), np.max(all_x)
    ymin, ymax = np.min(all_y), np.max(all_y)
    pad_x = max(0.15 * (xmax - xmin), 0.35)
    pad_y = max(0.15 * (ymax - ymin), 0.18)
    ax_phase.set_xlim(xmin - pad_x, xmax + pad_x)
    ax_phase.set_ylim(ymin - pad_y, ymax + pad_y)
    ax_phase.set_xlabel("x", color="#cccccc")
    ax_phase.set_ylabel("y", color="#cccccc")
    ax_phase.tick_params(colors="#aaaaaa")
    for spine in ax_phase.spines.values():
        spine.set_color("#333333")

    trail1_line, = ax_phase.plot([], [], color="#00e5ff", alpha=0.28, lw=1.1, zorder=2)
    trail2_line, = ax_phase.plot([], [], color="#ff3b5c", alpha=0.28, lw=1.1, zorder=2)
    trail1_dots = ax_phase.scatter([], [], zorder=3)
    trail2_dots = ax_phase.scatter([], [], zorder=3)
    elastic_line, = ax_phase.plot([], [], color="#ffd166", ls="--", lw=1.4, alpha=0.85, zorder=4)
    head1, = ax_phase.plot([], [], "o", color="#00e5ff", ms=8, zorder=5, label="Trajectoire 1")

    if args.x2 is not None and args.y2 is not None:
        label2 = f"Trajectoire 2 (depart ({args.x2:g}, {args.y2:g}))"
    else:
        label2 = f"Trajectoire 2 (eps={args.eps:g})"

    head2, = ax_phase.plot(
        [], [], "o", mfc="none", mec="#ff3b5c", mew=2.2, ms=11, zorder=6, label=label2
    )
    ax_phase.legend(loc="lower left", facecolor="#161616", edgecolor="#333333", labelcolor="white", fontsize=9)
    phase_title = ax_phase.set_title("", color="white", fontsize=12, fontweight="bold")

    # --- Panneau droit : Distance Delta_n ---
    ax_delta.set_facecolor("#0d0d0d")
    ax_delta.set_yscale("log")
    ax_delta.set_xlim(0, max(n_frames - 1, 1))
    ax_delta.set_ylim(1e-16, 10.0)
    ax_delta.set_xlabel("Iteration n", color="#cccccc")
    ax_delta.set_ylabel("Distance euclidienne Delta_n", color="#cccccc")
    ax_delta.tick_params(colors="#aaaaaa")
    ax_delta.grid(True, which="major", color="#262626", ls="--", lw=0.7)
    for spine in ax_delta.spines.values():
        spine.set_color("#333333")

    delta_curve, = ax_delta.plot([], [], color="#ffd166", lw=1.8)
    delta_head, = ax_delta.plot([], [], "o", color="white", ms=6)
    delta_title = ax_delta.set_title("", color="white", fontsize=12, fontweight="bold")

    fig.suptitle(f"Application de Henon — a = {a:g}, b = {b:g}", color="white", fontsize=14, fontweight="bold")
    plt.tight_layout(rect=[0, 0, 1, 0.94])

    trail_len = max(args.trail, 1)

    def update(frame):
        start = max(0, frame - trail_len + 1)
        m = frame - start + 1

        tx1, ty1 = x1[start:frame + 1], y1[start:frame + 1]
        tx2, ty2 = x2[start:frame + 1], y2[start:frame + 1]
        trail1_line.set_data(tx1, ty1)
        trail2_line.set_data(tx2, ty2)

        alphas = np.linspace(0.15, 0.75, m)
        sizes = np.linspace(14, 48, m)

        c1 = np.zeros((m, 4))
        c1[:, :3] = (0.0, 0.9, 1.0)
        c1[:, 3] = alphas
        trail1_dots.set_offsets(np.column_stack((tx1, ty1)))
        trail1_dots.set_facecolors(c1)
        trail1_dots.set_sizes(sizes)

        c2 = np.zeros((m, 4))
        c2[:, :3] = (1.0, 0.23, 0.36)
        c2[:, 3] = alphas
        trail2_dots.set_offsets(np.column_stack((tx2, ty2)))
        trail2_dots.set_facecolors(c2)
        trail2_dots.set_sizes(sizes)

        head1.set_data([x1[frame]], [y1[frame]])
        head2.set_data([x2[frame]], [y2[frame]])
        elastic_line.set_data([x1[frame], x2[frame]], [y1[frame], y2[frame]])

        ns = np.arange(frame + 1)
        delta_curve.set_data(ns, deltas_safe[:frame + 1])
        delta_head.set_data([frame], [deltas_safe[frame]])

        phase_title.set_text(f"Espace des phases — n = {frame}")
        delta_title.set_text(f"Ecart Delta_n = {deltas[frame]:.2e}")
        return (
            trail1_line, trail2_line, trail1_dots, trail2_dots,
            elastic_line, head1, head2, delta_curve, delta_head,
            phase_title, delta_title,
        )

    print(f"[+] Rendu de {n_frames} images pour a={a}, b={b} -> {out_path} ...")
    anim = FuncAnimation(fig, update, frames=n_frames, interval=1000 / args.fps, blit=False)

    if out_path.endswith(".mp4"):
        anim.save(out_path, writer=FFMpegWriter(fps=args.fps, bitrate=2400), dpi=130)
    else:
        anim.save(out_path, writer=PillowWriter(fps=args.fps), dpi=120)

    plt.close(fig)
    print(f"[+] Animation sauvegardee : {out_path}")


if __name__ == "__main__":
    main()

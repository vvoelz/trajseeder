import time
import numpy as np
import openmm as mm

""" This class is sepcifically for the user prepared script to be able to track minimization as it is
    often a point of failure. See the user prep script for usage. """

def _arg(args, key, default=float('nan')):
    try:
        return args[key]
    except (KeyError, IndexError):
        return default

class LoggerMinimizationReporter(mm.MinimizationReporter):
    def __init__(self, file, interval=100):
        super().__init__()
        self._out = file
        self._interval = interval
        self._start = time.monotonic()
        self._last_logged_energy = None
        self._prev_iteration = -1
        self.round = 0
        self.total_iterations = 0
        self.initial_energy = None
        self.final_energy = None

    def report(self, iteration, x, grad, args):
        energy = args['system energy']
        if self.initial_energy is None:
            self.initial_energy = energy
        self.final_energy = energy

        # Iteration index resets when OpenMM raises the restraint strength
        new_round = iteration <= self._prev_iteration
        if new_round:
            self.round += 1
            self._last_logged_energy = None  # delta across rounds isn't comparable
        self._prev_iteration = iteration
        self.total_iterations += 1

        if not np.isfinite(energy):
            self._out.write(f"Minimization round {self.round}, iteration {iteration}: energy is {energy}, aborting\n")
            return True

        if iteration % self._interval == 0:
            forces = np.linalg.norm(np.asarray(grad).reshape(-1, 3), axis=1)
            delta = "n/a" if self._last_logged_energy is None else f"{energy - self._last_logged_energy:+.4f}"
            self._last_logged_energy = energy

            self._out.write(
                f"Minimization round {self.round}, iteration {iteration}: "
                f"energy = {energy:.4f} kJ/mol (delta {delta}), "
                f"max force = {forces.max():.2f} kJ/mol/nm, "
                f"rms force = {np.sqrt((forces**2).mean()):.2f} kJ/mol/nm, "
                f"restraint strength = {_arg(args, 'restraint strength'):.3g}, "
                f"max constraint error = {_arg(args, 'max constraint error'):.2e}, "
                f"elapsed = {time.monotonic() - self._start:.1f}s\n"
            )
        return False
        
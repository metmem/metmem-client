from metmem import MetricLogger


def main() -> None:
    metrics = MetricLogger()
    metrics.log("loss", 0.42)
    metrics.log("loss", 0.31)
    metrics.log("accuracy", 0.88)
    print(metrics.summary())


if __name__ == "__main__":
    main()

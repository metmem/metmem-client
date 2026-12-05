package cmd

import (
	"os"

	"github.com/spf13/cobra"
)



// rootCmd represents the base command when called without any subcommands
var rootCmd = &cobra.Command{
	Use:   "metmem",
	Short: "Local metric logging for Python model-training workflows.",
	Long: `Metmem is designed to receive model-training metrics from Python
workflows and store them.`,
}

func Execute() {
	err := rootCmd.Execute()
	if err != nil {
		os.Exit(1)
	}
}


package main

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"log"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"sync"
	"time"

	"github.com/egoist/mygo"
)

type ModuleResult struct {
	Module  string `json:"module"`
	Success bool   `json:"success"`
	Message string `json:"message"`
}

type EngineResult struct {
	Status  string         `json:"status"`
	Digest  string         `json:"digest"`
	Paths   []string       `json:"paths"`
	Modules []ModuleResult `json:"modules"`
	Message string         `json:"message"`
	Report  string         `json:"report"`
}

type Desktop struct {
	mu     sync.Mutex
	window *mygo.Window
	config string
	out    string
	digest string
}

type Selection struct {
	Path      string `json:"path"`
	Confirmed bool   `json:"confirmed"`
}

func (d *Desktop) applySelection(current *string, paths []string) Selection {
	if len(paths) == 0 {
		return Selection{Path: *current}
	}
	*current, d.digest = paths[0], ""
	return Selection{Path: *current, Confirmed: true}
}

func (d *Desktop) ChooseConfig() (Selection, error) {
	d.mu.Lock()
	defer d.mu.Unlock()
	paths, err := mygo.Dialog.Open(mygo.OpenDialogOptions{
		Parent: d.window, Title: "选择 YAML 配置",
		Filters: []mygo.FileFilter{{Name: "YAML", Extensions: []string{"yml", "yaml"}}},
	})
	if err != nil {
		return Selection{}, err
	}
	return d.applySelection(&d.config, paths), nil
}

func (d *Desktop) ChooseOutput() (Selection, error) {
	d.mu.Lock()
	defer d.mu.Unlock()
	paths, err := mygo.Dialog.Open(mygo.OpenDialogOptions{
		Parent: d.window, Title: "选择空输出目录", Directory: true, CreateDirectories: true,
	})
	if err != nil {
		return Selection{}, err
	}
	return d.applySelection(&d.out, paths), nil
}

func (d *Desktop) Preview() (EngineResult, error) {
	d.mu.Lock()
	defer d.mu.Unlock()
	d.digest = ""
	result, err := d.run("preview")
	if err == nil && result.Status == "success" {
		d.digest = result.Digest
	}
	return result, err
}

func (d *Desktop) Generate() (EngineResult, error) {
	d.mu.Lock()
	defer d.mu.Unlock()
	if d.digest == "" {
		return EngineResult{}, errors.New("请先预览当前配置。")
	}
	result, err := d.run("generate")
	d.digest = ""
	return result, err
}

func (d *Desktop) OpenOutput() error {
	d.mu.Lock()
	defer d.mu.Unlock()
	if d.out == "" {
		return errors.New("请先选择输出目录。")
	}
	return mygo.Shell.OpenPath(d.out)
}

func (d *Desktop) run(mode string) (EngineResult, error) {
	if d.config == "" || d.out == "" {
		return EngineResult{}, errors.New("请选择 YAML 文件和空输出目录。")
	}
	directory, err := mygo.App.Path(mygo.PathUserData)
	if err != nil {
		return EngineResult{}, err
	}
	return runEngine(mode, d.config, d.out, filepath.Join(directory, "reports"), d.digest)
}

func runEngine(mode, config, output, reports, digest string) (EngineResult, error) {
	var result EngineResult
	resources, err := mygo.App.Path(mygo.PathResources)
	if err != nil {
		return result, err
	}
	name := "libra-engine"
	if runtime.GOOS == "windows" {
		name += ".exe"
	}
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Minute)
	defer cancel()
	cmd := exec.CommandContext(ctx, filepath.Join(resources, "libra-engine", name), mode, config, output, reports, digest)
	raw, err := cmd.Output()
	if errors.Is(ctx.Err(), context.DeadlineExceeded) {
		return result, errors.New("生成器运行超时。")
	}
	if err != nil {
		return result, fmt.Errorf("无法运行应用内的生成器：%w", err)
	}
	if err := json.Unmarshal(raw, &result); err != nil {
		return result, fmt.Errorf("生成器结果无法读取：%w", err)
	}
	switch result.Status {
	case "success", "partial_failure", "failure":
		return result, nil
	default:
		return result, errors.New("生成器未返回有效状态。")
	}
}

func verifyPackage(args []string) error {
	if len(args) != 4 {
		return errors.New("--verify-package requires a YAML file, output directory, report directory and result file")
	}
	result, err := runEngine("preview", args[0], args[1], args[2], "")
	if err != nil {
		return err
	}
	if result.Status != "success" || result.Digest == "" || len(result.Paths) == 0 {
		return fmt.Errorf("installed app preview failed: %s", result.Message)
	}
	entries, err := os.ReadDir(args[1])
	if err != nil || len(entries) != 0 {
		return errors.New("installed app preview wrote output")
	}
	if _, err := os.Stat(args[2]); !os.IsNotExist(err) {
		return errors.New("installed app preview created reports")
	}
	generated, err := runEngine("generate", args[0], args[1], args[2], result.Digest)
	if err != nil {
		return err
	}
	if generated.Status != "success" {
		return fmt.Errorf("installed app generation failed: %s", generated.Message)
	}
	data, err := json.Marshal(generated)
	if err != nil {
		return err
	}
	return os.WriteFile(args[3], data, 0600)
}

func main() {
	if len(os.Args) > 1 && os.Args[1] == "--verify-package" {
		if err := verifyPackage(os.Args[2:]); err != nil {
			log.Fatal(err)
		}
		return
	}

	desktop := &Desktop{}
	mygo.Bind(desktop)
	mygo.App.WhenReady(func() {
		desktop.window = mygo.NewWindow(mygo.WindowOptions{
			Title: "Libra Boot Low", Width: 980, Height: 700,
			MinWidth: 540, MinHeight: 520, URL: "/",
			BackgroundColor: "#f5f7fb",
		})
	})
	if err := mygo.App.Run(); err != nil {
		log.Fatal(err)
	}
}

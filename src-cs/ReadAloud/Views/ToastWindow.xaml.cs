using System.Windows;

namespace ReadAloud.Services;

public partial class ToastWindow : Window
{
    public ToastWindow()
    {
        InitializeComponent();
    }

    public void Show()
    {
        this.Show();
        this.Activate();
    }

    public void Hide()
    {
        this.Hide();
    }

    public void Announce(string message)
    {
        if (DataContext is ToastWindowViewModel vm)
        {
            vm.Message = message;
        }
    }
}
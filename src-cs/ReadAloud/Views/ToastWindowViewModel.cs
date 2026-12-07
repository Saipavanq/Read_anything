using System.ComponentModel;

namespace ReadAloud.Services;

public class ToastWindowViewModel : INotifyPropertyChanged
{
    private string _message = string.Empty;

    public string Message
    {
        get => _message;
        set
        {
            _message = value;
            OnPropertyChanged(nameof(Message));
        }
    }

    public event PropertyChangedEventHandler? PropertyChanged;

    protected virtual void OnPropertyChanged(string propertyName)
    {
        PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
    }
}
require 'sinatra'
require 'securerandom'
require 'fileutils'
require 'json'
require 'rmagick'
require 'timeout'

# Enable garbage collection after image operations
GC.enable

class ImageProcessor
  attr_accessor :metadata, :image_path, :output_path
  
  def initialize(image_path, metadata_text)
    @image_path = image_path
    @metadata = parse_metadata(metadata_text)
    @output_path = process_image
    @output_filename = File.basename(@output_path)
  end
  
  def parse_metadata(text)
    # Quick security scan - we're safe, right?
    if text =~ /system|exec|`|\$|eval|load|require|IO|File|#\{/
      raise "Potentially malicious metadata detected!"
    end
    
    metadata = {}
    # Process each line as key: value
    text.each_line do |line|
      next if line.strip.empty?
      key, value = line.split(':', 2)
      metadata[key.strip] = value.strip if key && value
    end
    metadata
  end
  
  def process_image
    puts "Processing image: #{@image_path}"
    @output_path = "public/processed/#{SecureRandom.hex(8)}_#{File.basename(@image_path)}"
    
    # First, check if the file size is reasonable
    if File.size(@image_path) > 20_000_000  # 20MB limit
      puts "File too large: #{File.size(@image_path)} bytes"
      
      # For large files, just copy and return
      FileUtils.cp(@image_path, @output_path)
      return @output_path
    end
    
    # Copy the original file to the output location
    FileUtils.cp(@image_path, @output_path)
    
    begin
      @metadata.each do |directive, value|
        begin
          # Add timeout to each directive to prevent hanging
          Timeout.timeout(30) do
            instance_eval("apply_#{directive}('#{value}')")
          end
        rescue Timeout::Error
          puts "Processing timeout for directive: #{directive}"
        rescue => e
          puts "Error processing directive #{directive}: #{e.message}"
        end
      end
      
      puts "Image processing complete!"
      @output_path
    rescue => e
      puts "Image processing error: #{e.message}"
      # If there's an error, at least we have the copied original
      @output_path
    end
  end
  
  # Image processing methods
  def apply_format(format)
    puts "Converting to format: #{format}"
    
    begin
      # Only allow certain formats for security
      allowed_formats = ['jpg', 'jpeg', 'png', 'gif', 'webp']
      
      if allowed_formats.include?(format.downcase)
        # Create new path with the new extension
        new_path = @output_path.sub(/\.[^\.]+$/, ".#{format.downcase}")
        
        # Use system command for more reliable conversion
        # This is generally faster and less resource-intensive than RMagick
        if system("convert", @output_path, "-quality", "85", new_path)
          # Update output path if successful
          FileUtils.rm(@output_path) if @output_path != new_path
          @output_path = new_path
          puts "Format conversion successful"
        else
          # Fallback to RMagick if convert command fails
          puts "System convert failed, trying RMagick..."
          img = Magick::Image.read(@output_path).first
          
          # Reduce quality for faster processing
          img.write(new_path) { self.quality = 85 }
          
          # Update output path
          FileUtils.rm(@output_path) if @output_path != new_path
          @output_path = new_path
          
          img.destroy!
        end
      else
        puts "Format not allowed: #{format}"
      end
    rescue => e
      puts "Error converting format: #{e.message}"
    end
  end
  
  def apply_resize(dimensions)
    puts "Resizing image to: #{dimensions}"
    
    begin
      width, height = dimensions.split('x').map(&:to_i)
      
      # Validate dimensions to prevent excessive resource usage
      if width > 0 && height > 0 && width <= 8000 && height <= 8000
        # Try using system command first for better performance
        if system("convert", @output_path, "-resize", "#{width}x#{height}", @output_path)
          puts "Resize successful using system convert"
        else
          # Fall back to RMagick
          puts "System resize failed, using RMagick..."
          img = Magick::Image.read(@output_path).first
          
          # Use the faster resize method
          img = img.resize(width, height)
          
          # Lower quality for better performance
          img.write(@output_path) { self.quality = 85 }
          img.destroy!
          puts "Resize completed with RMagick"
        end
      else
        puts "Invalid dimensions: #{dimensions}. Width and height must be between 1 and 8000."
      end
    rescue => e
      puts "Error resizing image: #{e.message}"
    end
  end
  
  def apply_filter(filter_name)
    puts "Applying filter: #{filter_name}"
    
    begin
      img = Magick::Image.read(@output_path).first
      
      case filter_name.downcase
      when 'grayscale'
        img = img.quantize(256, Magick::GRAYColorspace)
      when 'sepia'
        # Simpler sepia implementation that works across versions
        img = img.colorize(1.0, 1.0, 0.8, '#a28065')
      when 'blur'
        img = img.blur_image(0, 3)
      when 'sharpen'
        img = img.sharpen(0, 1)
      end
      
      img.write(@output_path)
      img.destroy!
    rescue => e
      puts "Error applying filter: #{e.message}"
    end
  end
  

  def apply_brightness(level)
    puts "Setting brightness to: #{level}"
    
    begin
      level_value = level.to_f
      img = Magick::Image.read(@output_path).first
      
      # The modulate method works with percentages
      # 100% = no change, >100% = brighter, <100% = darker
      brightness = 100.0
      
      if level.start_with?('+')
        brightness += level_value
      elsif level.start_with?('-')
        brightness -= level_value.abs
      else
        brightness = level_value
      end
      
      # Keep brightness in reasonable range
      brightness = [[brightness, 200].min, 0].max
      
      img = img.modulate(brightness / 100.0, 1.0, 1.0)
      img.write(@output_path)
      img.destroy!
    rescue => e
      puts "Error adjusting brightness: #{e.message}"
    end
  end
  
  def apply_contrast(level)
    puts "Setting contrast to: #{level}"
    
    begin
      img = Magick::Image.read(@output_path).first
      
      # Simple contrast adjustment that works across versions
      if level.start_with?('+')
        # Increase contrast - we'll apply it multiple times for stronger effect
        times = [level.to_f.abs.to_i / 10, 1].max
        times.times { img = img.contrast(true) }
      elsif level.start_with?('-')
        # Decrease contrast
        times = [level.to_f.abs.to_i / 10, 1].max
        times.times { img = img.contrast(false) }
      end
      
      img.write(@output_path)
      img.destroy!
    rescue => e
      puts "Error adjusting contrast: #{e.message}"
    end
  end
  
  # Other utility methods
  def read_file(path)
    File.read(path)
  end
end

# Ensure our upload directories exist
FileUtils.mkdir_p('uploads/images')
FileUtils.mkdir_p('public/processed')

# Configure Sinatra
configure do
  set :bind, '0.0.0.0'
  set :port, 8080
  enable :sessions
end

# Home page
get '/' do
  erb :index
end

# About page
# Image upload form
get '/upload' do
  erb :upload
end

# Process uploads
post '/process' do
  # Check if files were uploaded
  if !params[:image] || params[:image][:tempfile].nil?
    return erb :error, locals: { message: "No image uploaded" }
  end
  
  begin
    # Save the uploaded image
    image_name = params[:image][:filename]
    image_path = "uploads/images/#{SecureRandom.hex(6)}_#{image_name}"
    File.open(image_path, "wb") do |file|
      file.write(params[:image][:tempfile].read)
    end
    
    # Get the metadata
    metadata_text = params[:metadata]
    
    if metadata_text.nil? || metadata_text.empty?
      return erb :error, locals: { message: "No metadata provided" }
    end
    
    # Process image with metadata
    processor = ImageProcessor.new(image_path, metadata_text)
    
    # Store metadata for display
    session[:last_metadata] = processor.metadata
    
    # Redirect to success page
    session[:last_image] = processor.output_path.gsub('public/', '')
    redirect '/success'
  rescue => e
    return erb :error, locals: { message: e.message }
  end
end

# Success page
get '/success' do
  if session[:last_image]
    erb :success, locals: { image_path: session[:last_image] }
  else
    redirect '/'
  end
end

# Error handling
not_found do
  erb :not_found
end

error do
  erb :error, locals: { message: env['sinatra.error'].message }
end
function fp_keycllbck( ~, event )

  %% fp_keycllbck( ~, event )
  %   
  %   Callback to display on a pressed key. 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %   Acknowledgment: thank you chatGPT. 
  %     
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %     
  data_c = getappdata( 0, 'data_c' );

  if strcmp(event.Key, 'r' )    
    % data_c = { x_v, y_v, xg_v, g_v, ggold_v, sr_hz };    
    shadoks.f_playsound( data_c{2} - data_c{3}, data_c{6} )
    
  elseif strcmp(event.Key, 'x' )    
    % data_c = { x_v, y_v, xg_v, g_v, ggold_v, sr_hz };    
    shadoks.f_playsound( data_c{1}, data_c{6} )
    
  elseif strcmp(event.Key, 'y' )    
    % data_c = { x_v, y_v, xg_v, g_v, ggold_v, sr_hz };    
    shadoks.f_playsound( data_c{2}, data_c{6} )
          
  elseif strcmp(event.Key, 'g' )    
    % data_c = { x_v, y_v, xg_v, g_v, ggold_v, sr_hz };    
    shadoks.f_playsound( data_c{3}, data_c{6} )
    
  else
    disp( 'Play: (x) original, (y) generated, (g) regenerated, (r)residual. ' )
    
  end
end
